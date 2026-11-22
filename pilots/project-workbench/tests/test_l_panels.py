import importlib.util
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from workbench.cuts import cut_lists
from workbench.model import geometry, load, takeoff, validate
from workbench.panels import panel_stiffeners, polygon_area

ROOT = Path(__file__).resolve().parents[1]


def l_case():
    p = load(ROOT / "tests/fixtures/project.json")
    p['repair_strategy'] = dict(layout='two_l_panels', source='Synthetic two-L study',
                                cover_supports={'status': 'TBD'})
    for key, value in dict(patch_width=12.5, patch_height=38, drywall_thickness=.625,
                           opening_x=2.75, opening_y=16.25, opening_width=8,
                           opening_height=8, cover_overlap=1).items():
        p['measurements'][key] = dict(value=value, status='proposed', source='Synthetic study')
    return validate(p)


def inside(points, x, y):
    result = False
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        if (ay > y) != (by > y) and x < ax + (y-ay)*(bx-ax)/(by-ay):
            result = not result
    return result


def stiffener_case():
    p = l_case()
    p['repair_strategy']['right_stud_landing'] = dict(value=1.5, status='measured', source='Synthetic')
    p['repair_strategy']['backing_design'] = dict(
        status='proposed', source='Synthetic', pipe_top_gap=1, pipe_radius=.3125, elbow_radius=1,
        pipe_center_z=-1.55, left_run_extension=4, left_pipe_gap=1, backer_width=2.5,
        backer_thickness=.75, header_pipe_gap=.25, header_height=2.5)
    p['repair_strategy']['panel_stiffeners'] = dict(
        status='proposed', source='Synthetic', setback=1, strip_width=1.5, thickness=.375,
        perimeter_gap=.25, attachment='TBD')
    return validate(p)


class LPanelTests(unittest.TestCase):
    def test_stiffeners_belong_to_separate_panels_and_leave_vertical_cut_buffers(self):
        p = stiffener_case()
        study = panel_stiffeners(p)
        self.assertEqual(study['status'], 'proposed')
        self.assertAlmostEqual(study['modeled_riser_clearance'], .2375)
        self.assertEqual(study['vertical_cut_buffer'], 1)
        pieces = {r['id']: r for r in geometry(p)['pieces']}
        for r in study['pieces']:
            self.assertEqual((r['x'], r['width'], r['height'], r['depth']), (1.5, 9.25, 1.5, .375))
            for x, y in [(r['x'], r['y']), (r['x']+r['width'], r['y']),
                         (r['x'], r['y']+r['height']), (r['x']+r['width'], r['y']+r['height'])]:
                self.assertTrue(inside(pieces[r['panel_id']]['points'], x, y))
        lower, upper = study['pieces']
        self.assertEqual(lower['y']+lower['height'], 15.25)
        self.assertEqual(upper['y'], 25.25)
        self.assertEqual(geometry(p)['fixed_area'], 411/144)

    def test_stiffener_conflicts_are_rejected_and_unknown_positions_do_not_produce_cuts(self):
        for key, value in [('setback', 0), ('setback', 13), ('strip_width', 20),
                           ('thickness', .75), ('perimeter_gap', 5)]:
            p = stiffener_case()
            p['repair_strategy']['panel_stiffeners'][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate(p)
        p = stiffener_case()
        p['measurements']['opening_y'] = dict(value=None, status='unknown', source='')
        validate(p)
        self.assertEqual(panel_stiffeners(p)['status'], 'unknown')
        self.assertTrue(all(r['width'] is None for r in cut_lists(p)['stiffeners']))

    @unittest.skipUnless(importlib.util.find_spec('ezdxf'), 'Optional CAD runtime')
    def test_stiffener_package_has_two_candidate_rectangles_and_retains_L_drawings(self):
        import ezdxf

        from workbench.cut_package import build_package

        p = stiffener_case()
        archive, manifest = build_package(p)
        ribs = [r for r in manifest['drawings'] if r['stage'] == 'stiffeners']
        self.assertEqual(len(ribs), 2)
        self.assertEqual(len([r for r in manifest['drawings'] if r['shape'] == 'L']), 4)
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            for r in ribs:
                doc = ezdxf.read(io.StringIO(package.read(r['files']['dxf']).decode()))
                self.assertFalse(doc.audit().has_errors)
                self.assertEqual((r['width'], r['height']), (9.25, 1.5))
                self.assertIn('ATTACHMENT TBD', package.read(r['files']['svg']).decode())
    def test_backing_study_requires_gaps_top_overlap_and_a_sensible_elbow(self):
        p = l_case()
        d = dict(status='proposed', source='Synthetic pipe/backing study', pipe_top_gap=1,
                 pipe_radius=.3125, elbow_radius=1, pipe_center_z=-1.55,
                 left_run_extension=4, left_pipe_gap=1, backer_width=2.5,
                 backer_thickness=.75, header_pipe_gap=.25, header_height=2.5)
        p['repair_strategy']['backing_design'] = d
        validate(p)
        for key, value in [('pipe_top_gap', -1), ('header_pipe_gap', 1),
                           ('elbow_radius', .25), ('left_pipe_gap', 40),
                           ('header_height', .5), ('pipe_center_z', float('nan'))]:
            before = d[key]
            d[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(p)
            d[key] = before

    def test_two_boards_cover_everywhere_except_the_access_without_overlap(self):
        g = geometry(l_case())
        self.assertEqual(len(g['pieces']), 2)
        self.assertTrue(all(len(piece['points']) == 6 for piece in g['pieces']))
        self.assertAlmostEqual(sum(polygon_area(piece['points']) for piece in g['pieces']), 411)
        self.assertEqual(g['fixed_area'], 411/144)
        self.assertEqual(g['side_infill_area'], 0)
        for xi in range(50):
            for yi in range(76):
                x, y = xi/4+.125, yi/2+.125
                in_access = 2.75 < x < 10.75 and 16.25 < y < 24.25
                self.assertEqual(sum(inside(piece['points'], x, y) for piece in g['pieces']),
                                 0 if in_access else 1, (x, y))

    def test_net_takeoff_known_before_placement_but_no_drywall_drawings_invented(self):
        p = l_case()
        for key in ('opening_x', 'opening_y', 'cover_overlap'):
            p['measurements'][key] = dict(value=None, status='unknown', source='')
        g = geometry(p)
        self.assertEqual(g['status'], 'unknown')
        self.assertEqual(g['fixed_area'], 411/144)
        self.assertEqual(takeoff(p)[0]['required'], 411/144)
        rows = cut_lists(p)['drywall']
        self.assertTrue(all(row['status'] == 'unknown' for row in rows))
        self.assertTrue(all(row.get('outline') is None for row in rows))
        self.assertIsNone(g['cover_area'])

    def test_blank_bounds_are_distinct_from_net_area_and_notches(self):
        rows = cut_lists(l_case())['drywall']
        lower, upper, cover = rows
        self.assertEqual((lower['width'], lower['height']), (12.5, 24.25))
        self.assertEqual((upper['width'], upper['height']), (12.5, 21.75))
        self.assertEqual(lower['notch'], dict(corner='upper_right', width=9.75, height=8))
        self.assertEqual(upper['notch'], dict(corner='lower_left', width=10.75, height=8))
        self.assertEqual(sum(polygon_area(r['outline']) for r in rows[:2]), 411)
        self.assertGreater(sum(r['width']*r['height'] for r in rows[:2]), 411)
        self.assertEqual((cover['width'], cover['height']), (10, 10))

    def test_invalid_legs_or_stud_intrusion_cannot_emit_cut_geometry(self):
        for x, y in ((0, 16), (4.5, 16), (2.75, 0), (2.75, 31)):
            p = l_case()
            p['repair_strategy']['right_stud_landing'] = dict(value=1, status='proposed', source='Synthetic')
            p['measurements']['opening_x']['value'] = x
            p['measurements']['opening_y']['value'] = y
            self.assertEqual(geometry(p)['status'], 'invalid')
            self.assertTrue(all(r['status'] == 'invalid' for r in cut_lists(p)['drywall'][:2]))

    @unittest.skipUnless(importlib.util.find_spec('ezdxf'), 'Optional CAD runtime')
    def test_dxf_and_svg_preserve_notches_and_dimension_them(self):
        import ezdxf

        from workbench.cut_package import build_package

        archive, _ = build_package(l_case())
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            manifest = json.loads(package.read('manifest.json'))
            row = next(row for row in manifest['drawings'] if row['stage'] == 'drywall' and row['id'] == 'repair-bottom')
            doc = ezdxf.read(io.StringIO(package.read(row['files']['dxf']).decode()))
            outline = doc.modelspace().query('LWPOLYLINE[layer=="W-CUT"]')[0]
            self.assertEqual(len(outline), 6)
            self.assertTrue(outline.closed)
            self.assertAlmostEqual(polygon_area([list(pt) for pt in outline.get_points('xy')]),
                                   cut_lists(l_case())['drywall'][0]['net_area_ft2']*144)
            self.assertEqual(len(doc.modelspace().query('DIMENSION')), 4)
            self.assertFalse(doc.audit().has_errors)
            self.assertIn('<polygon', package.read(row['files']['svg']).decode())

    @unittest.skipUnless(importlib.util.find_spec('ifcopenshell'), 'Optional IFC runtime')
    def test_ifc_tessellation_keeps_the_L_cutouts(self):
        import ifcopenshell
        import ifcopenshell.geom
        import ifcopenshell.util.shape

        from workbench.ifc import export_ifc

        p = l_case()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'l-panels.ifc'
            export_ifc(p, path)
            model = ifcopenshell.open(path)
            pieces = [e for e in model.by_type('IfcPlate') if e.Tag != 'temporary-cover']
            self.assertEqual(len(pieces), 2)
            volume = 0
            for piece in pieces:
                body = piece.Representation.Representations[0].Items[0]
                self.assertEqual(body.SweptArea.is_a(), 'IfcArbitraryClosedProfileDef')
                shape = ifcopenshell.geom.create_shape(ifcopenshell.geom.settings(), piece)
                self.assertGreater(len(shape.geometry.faces), 0)
                volume += ifcopenshell.util.shape.get_volume(shape.geometry)
            self.assertAlmostEqual(volume, 411*.625*.0254**3, places=8)


if __name__ == '__main__':
    unittest.main()
