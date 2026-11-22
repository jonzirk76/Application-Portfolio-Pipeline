import importlib.util
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from test_l_panels import inside, stiffener_case

from workbench.cuts import cut_lists
from workbench.model import geometry, validate
from workbench.panels import panel_stiffeners, polygon_area


def single_case():
    p = stiffener_case()
    p['repair_strategy']['layout'] = 'single_panel'
    p['repair_strategy']['access_cutting'] = dict(
        status='proposed', source='Synthetic sequence', sequence='after_attachment',
        finish_allowance_per_edge=.0625)
    p['measurements']['opening_x']['value'] = 2.25
    return validate(p)


class SinglePanelTests(unittest.TestCase):
    def test_one_board_has_a_real_void_and_one_full_size_handling_blank(self):
        p = single_case()
        g = geometry(p)
        self.assertEqual(len(g['pieces']), 1)
        piece = g['pieces'][0]
        self.assertEqual(piece['id'], 'repair-panel')
        self.assertEqual(polygon_area(piece['points']), 475)
        self.assertEqual(polygon_area(piece['holes'][0]), 64)
        self.assertEqual(g['fixed_area'], 411/144)
        for xi in range(50):
            for yi in range(76):
                x, y = xi/4+.125, yi/2+.125
                covered = inside(piece['points'], x, y) and not inside(piece['holes'][0], x, y)
                self.assertEqual(covered, not (2.25 < x < 10.25 and 16.25 < y < 24.25))
        self.assertEqual({r['panel_id'] for r in panel_stiffeners(p)['pieces']}, {'repair-panel'})

    def test_cut_lists_distinguish_finished_template_and_marks_from_after_mounting_cut(self):
        p = single_case()
        p['mockup_study'] = dict(status='proposed', source='Synthetic', opening_height=8,
                                 opening_y=16.25, cover_overlap=1, tape_overlap=1,
                                 tape_margins=dict(left=1, right=0, top=1, bottom=1))
        cuts = cut_lists(validate(p))
        board, cover = cuts['drywall']
        template = cuts['cardboard'][0]
        self.assertEqual((board['width'], board['height']), (12.5, 38))
        self.assertEqual((template['width'], template['height']), (13.5, 40))
        self.assertEqual(board['opening'], dict(x=2.25, y=16.25, width=8, height=8,
                                              action='mark_only_before_attachment'))
        self.assertEqual(template['opening'], dict(x=3.25, y=17.25, width=8, height=8,
                                                 action='cut_template'))
        self.assertEqual(board['cut_guide'], dict(x=2.3125, y=16.3125, width=7.875,
                        height=7.875, allowance_per_edge=.0625, action='cut_after_attachment'))
        self.assertIsNone(template['cut_guide'])
        self.assertEqual(cuts['later'], [])
        self.assertEqual(cover['id'], 'temporary-cover')

    def test_invalid_or_unlocated_openings_cannot_be_issued_as_a_ready_drawing(self):
        for key, value in [('opening_x', 0), ('opening_y', 0), ('opening_x', 4)]:
            p = single_case()
            p['measurements'][key]['value'] = value
            self.assertEqual(geometry(p)['status'], 'invalid')
            self.assertEqual(cut_lists(p)['drywall'][0]['status'], 'invalid')
            self.assertIsNone(cut_lists(p)['drywall'][0]['outline'])
        p = single_case()
        p['measurements']['opening_x'] = dict(value=None, status='unknown', source='')
        self.assertEqual(cut_lists(p)['drywall'][0]['status'], 'unknown')
        self.assertIsNone(cut_lists(p)['drywall'][0]['cut_guide'])
        for value in (0, 4, float('nan')):
            p = single_case()
            p['repair_strategy']['access_cutting']['finish_allowance_per_edge'] = value
            with self.assertRaises(ValueError):
                validate(p)

    @unittest.skipUnless(importlib.util.find_spec('ezdxf'), 'Optional CAD runtime')
    def test_drywall_dxf_marks_the_void_but_cardboard_actually_cuts_it(self):
        import ezdxf

        from workbench.cut_package import build_package

        p = single_case()
        p['measurements']['cover_overlap'] = dict(value=None, status='unknown', source='')
        archive, manifest = build_package(p)
        self.assertEqual(len(manifest['drawings']), 4)  # one per material plus two optional ribs
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            for stage, outer_count in [('drywall', 1), ('cardboard', 2)]:
                row = next(r for r in manifest['drawings'] if r['stage'] == stage)
                doc = ezdxf.read(io.StringIO(package.read(row['files']['dxf']).decode()))
                self.assertFalse(doc.audit().has_errors)
                self.assertEqual(len(doc.modelspace().query('LWPOLYLINE[layer=="W-CUT"]')), outer_count)
                marks = doc.modelspace().query('LWPOLYLINE[layer=="W-ACCESS-MARK"]')
                self.assertEqual(len(marks), int(stage == 'drywall'))
                guides = doc.modelspace().query('LWPOLYLINE[layer=="W-AFTER-CUT"]')
                self.assertEqual(len(guides), int(stage == 'drywall'))
                self.assertEqual(len(doc.modelspace().query('DIMENSION')), 6)
                if stage == 'drywall':
                    self.assertAlmostEqual(polygon_area([list(pt) for pt in guides[0].get_points('xy')]), 7.875**2)
                    self.assertIn('ATTACH INTACT', package.read(row['files']['svg']).decode())
            self.assertEqual(json.loads(package.read('project.json'))['repair_strategy']['layout'], 'single_panel')

    @unittest.skipUnless(importlib.util.find_spec('ifcopenshell'), 'Optional IFC runtime')
    def test_ifc_exports_one_plate_with_a_void_and_correct_net_volume(self):
        import ifcopenshell
        import ifcopenshell.geom
        import ifcopenshell.util.shape

        from workbench.ifc import export_ifc

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'single.ifc'
            export_ifc(single_case(), path)
            model = ifcopenshell.open(path)
            panels = [e for e in model.by_type('IfcPlate') if e.Tag != 'temporary-cover']
            self.assertEqual(len(panels), 1)
            self.assertEqual(panels[0].Representation.Representations[0].Items[0].SweptArea.is_a(),
                             'IfcArbitraryProfileDefWithVoids')
            shape = ifcopenshell.geom.create_shape(ifcopenshell.geom.settings(), panels[0])
            self.assertAlmostEqual(ifcopenshell.util.shape.get_volume(shape.geometry), 411*.625*.0254**3, places=8)
