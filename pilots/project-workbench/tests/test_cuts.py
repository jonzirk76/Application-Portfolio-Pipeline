import copy
import csv
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from workbench.cuts import cut_lists
from workbench.model import geometry, load, validate
from workbench.report import write_report

SEED = Path(__file__).parent / 'fixtures/project.json'


def staged():
    p = load(SEED)
    p['repair_strategy'] = {'layout': 'top_bottom_deferred_sides',
                            'cover_supports': {'left': 'shared_left_backer', 'right': 'existing_right_stud'},
                            'source': 'Synthetic staged study'}
    for key, value in {'patch_width': 9, 'patch_height': 35, 'drywall_thickness': 0.625}.items():
        p['measurements'][key] = {'value': value, 'status': 'proposed', 'source': 'Synthetic boundary'}
    p['mockup_study'] = {'status': 'proposed', 'opening_height': 8, 'opening_y': 14,
                         'cover_overlap': 1, 'tape_overlap': 1, 'source': 'Synthetic accepted study'}
    return validate(p)


def widened():
    p = staged()
    p['measurements']['patch_width']['value'] = 12
    p['mockup_study']['opening_height'] = 10
    p['mockup_study']['tape_margins'] = {'left': 1, 'right': 0, 'top': 1, 'bottom': 1}
    p['repair_strategy']['right_stud_landing'] = {
        'value': 1, 'status': 'proposed', 'source': 'Synthetic approximate landing',
    }
    return validate(p)


def rectangular_phase():
    p = widened()
    for key, value in dict(patch_width=12.5, patch_height=38, opening_height=8,
                           opening_y=16.25).items():
        p['measurements'][key] = dict(value=value, status='proposed', source='Synthetic rectangle phase')
    p['repair_strategy'].update(cover_right_edge='repair_boundary', defer_side_infill_dimensions=True)
    p['repair_strategy']['right_stud_landing']['value'] = 1.5
    return validate(p)


def true_size_case():
    p = rectangular_phase()
    p['mockup_study'].update(tape_overlap=0, tape_margins=dict.fromkeys(
        ('left', 'right', 'top', 'bottom'), 0), include_backing=True)
    p['repair_strategy']['backing_design'] = dict(
        status='proposed', source='Synthetic backing', pipe_top_gap=1, pipe_radius=.3125,
        elbow_radius=1, pipe_center_z=-1.55, left_run_extension=4, left_pipe_gap=1,
        backer_width=2.5, backer_thickness=.75, header_pipe_gap=.25, header_height=2.5)
    return validate(p)


class CutTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec('ezdxf'), 'Optional CAD runtime')
    def test_reported_member_package_keeps_board_height_warning(self):
        from workbench.cut_package import build_package

        p = true_size_case()
        p['repair_strategy']['backing_design'].update(
            layout='stacked_field_fit', left_length=35, header_length=11,
            header_panel_overlap=1.375, backer_width=3.5, header_height=3.5,
            backer_thickness=1, cut_status='measured')
        p['issues'].append(dict(id='coverage-height-recheck', title='Synthetic datum check',
                                status='open', blocks=['layout'], evidence='Synthetic field doubt', resolution=''))
        archive, manifest = build_package(validate(p))
        self.assertEqual(len(manifest['drawings']), 9)
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            self.assertIn('HOLD FINAL BOARD CUTS', package.read('README.md').decode())
            self.assertIn('HOLD FINAL BOARD CUTS', package.read('drawings/drywall-repair-top.svg').decode())
            cuts = json.loads(package.read('cut-lists.json'))
            self.assertTrue(all(r['status'] == 'measured' for r in cuts['backing']))
            self.assertEqual((cuts['backing'][0]['width'], cuts['backing'][0]['height']), (3.5, 35))

    def test_reported_stacked_member_cuts_do_not_change_with_wall_height(self):
        p = true_size_case()
        d = p['repair_strategy']['backing_design']
        d.update(layout='stacked_field_fit', left_length=35, header_length=11,
                 header_panel_overlap=1.375, backer_width=3.5, header_height=3.5,
                 backer_thickness=1, cut_status='measured')
        before = copy.deepcopy(p)
        cuts = cut_lists(validate(p))
        self.assertEqual([(r['width'], r['height'], r['thickness']) for r in cuts['backing']],
                         [(3.5, 35, 1), (11, 3.5, 1)])
        self.assertTrue(all(r['status'] == 'measured' for r in cuts['backing']))
        self.assertEqual(p, before)
        p['measurements']['patch_height']['value'] = 39
        self.assertEqual(cut_lists(validate(p))['backing'], cuts['backing'])
        for key, value in [('left_length', 0), ('header_length', -1),
                           ('header_panel_overlap', 3.5), ('left_length', 38)]:
            bad = copy.deepcopy(before)
            bad['repair_strategy']['backing_design'][key] = value
            with self.assertRaises(ValueError):
                validate(bad)

    def test_true_size_templates_include_saved_backing_and_track_design_changes(self):
        p = true_size_case()
        before = copy.deepcopy(p)
        cuts = cut_lists(p)
        self.assertEqual([(r['width'], r['height']) for r in cuts['cardboard']],
                         [(12.5, 16.25), (12.5, 13.75), (13.5, 10), (2.5, 35.375), (11, 2.5)])
        self.assertTrue(all(not any(r['margins'].values()) for r in cuts['cardboard']))
        self.assertEqual([r['thickness'] for r in cuts['backing']], [.75, .75])
        self.assertEqual([r['reference_thickness'] for r in cuts['cardboard'][-2:]], [.75, .75])
        self.assertIsNone(cuts['drywall'][2]['width'])  # Cover example isn't a final cut.
        self.assertEqual(p, before)
        p['measurements']['patch_height']['value'] += 1
        p['repair_strategy']['right_stud_landing']['value'] += .25
        updated = cut_lists(validate(p))
        self.assertEqual(updated['backing'][0]['height'], 36.375)
        self.assertEqual(updated['backing'][1]['width'], 10.75)

    def test_backing_templates_keep_missing_inputs_unknown_and_export_csv(self):
        p = true_size_case()
        with tempfile.TemporaryDirectory() as temp:
            write_report(p, temp, SEED)
            rows = list(csv.DictReader(io.StringIO((Path(temp)/'cut-list.csv').read_text())))
            wood = [r for r in rows if r['stage'] == 'backing']
            self.assertEqual([(r['width'], r['height']) for r in wood], [('2.5', '35.375'), ('11.0', '2.5')])
            template = next(r for r in rows if r['stage'] == 'cardboard' and r['id'] == 'left-backer')
            self.assertEqual((template['represents'], template['reference_thickness']), ('wood', '0.75'))
        del p['repair_strategy']['backing_design']
        self.assertTrue(all(r['status'] == 'unknown' and r['width'] is None for r in cut_lists(validate(p))['backing']))
        p['mockup_study']['include_backing'] = 'yes'
        with self.assertRaises(ValueError):
            validate(p)

    @unittest.skipUnless(importlib.util.find_spec('ezdxf'), 'Optional CAD runtime')
    def test_true_size_package_has_no_duplicate_outline_and_includes_backing(self):
        import ezdxf

        from workbench.cut_package import build_package

        archive, manifest = build_package(true_size_case())
        self.assertEqual(len(manifest['drawings']), 9)
        self.assertEqual(len([r for r in manifest['drawings'] if r['stage'] == 'backing']), 2)
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            for row in manifest['drawings']:
                doc = ezdxf.read(io.StringIO(package.read(row['files']['dxf']).decode()))
                self.assertEqual(doc.units, ezdxf.units.IN)
                self.assertFalse(doc.audit().has_errors)
                self.assertEqual(len(doc.modelspace().query('LWPOLYLINE[layer=="W-DRYWALL-MARK"]')), 0)
                points = list(doc.modelspace().query('LWPOLYLINE[layer=="W-CUT"]')[0].get_points('xy'))
                self.assertEqual(max(x for x, y in points)-min(x for x, y in points), row['width'])
                self.assertEqual(max(y for x, y in points)-min(y for x, y in points), row['height'])

    def test_rectangles_defer_all_side_sizes_and_cover_stops_at_right_wall(self):
        p = rectangular_phase()
        cuts = cut_lists(p)
        self.assertEqual([(r['width'], r['height']) for r in cuts['drywall'][:2]],
                         [(12.5, 16.25), (12.5, 13.75)])
        self.assertEqual(cuts['drywall'][2]['status'], 'unknown')
        self.assertEqual([(r['width'], r['height']) for r in cuts['cardboard']],
                         [(13.5, 17.25), (13.5, 14.75), (13.5, 10)])
        self.assertTrue(all(r['width'] is None and r['height'] is None for r in cuts['later']))
        self.assertTrue(all(r['status'] == 'unknown' for r in cuts['later']))
        g = geometry(p)
        self.assertEqual(g['opening'], dict(x=0, y=16.25, width=11, height=8))
        self.assertEqual(g['fixed_area'], 375/144)
        self.assertIsNone(g['side_infill_area'])
        self.assertEqual(g['later_pieces'], [])
        p['measurements']['cover_overlap'] = dict(value=1, status='proposed', source='Synthetic cover')
        # Old future sizes cannot silently become a permanent design in this phase.
        for key, value in dict(opening_x=2.25, opening_width=8).items():
            p['measurements'][key] = dict(value=value, status='proposed', source='Old study')
        g = geometry(validate(p))
        self.assertIsNone(g['future_opening'])
        self.assertEqual(g['cover'], dict(id='temporary-cover', x=-1, y=15.25, width=13.5, height=10))
        self.assertEqual(g['cover']['x']+g['cover']['width'], 12.5)
        self.assertEqual(cut_lists(p)['drywall'][2]['width'], g['cover']['width'])
        self.assertEqual(g['cover_area'], 135/144)

    @unittest.skipUnless(importlib.util.find_spec('ezdxf'), 'Optional CAD runtime')
    def test_rectangular_phase_package_has_only_simple_contours_and_defers_actual_cover(self):
        import ezdxf

        from workbench.cut_package import build_package

        p = rectangular_phase()
        archive, manifest = build_package(p)
        self.assertEqual(len(manifest['drawings']), 5)
        self.assertEqual(len([r for r in manifest['drawings'] if r['stage'] == 'drywall']), 2)
        self.assertTrue(all(r['id'] != 'temporary-cover' or r['stage'] == 'cardboard'
                            for r in manifest['drawings']))
        self.assertEqual({r['id'] for r in manifest['omitted']}, {'temporary-cover', 'infill-left', 'infill-right'})
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            for row in manifest['drawings']:
                doc = ezdxf.read(io.StringIO(package.read(row['files']['dxf']).decode()))
                self.assertFalse(doc.audit().has_errors)
                self.assertEqual(len(doc.modelspace().query('LWPOLYLINE[layer=="W-CUT"]')), 1)
                self.assertEqual(len(doc.modelspace().query('LWPOLYLINE[layer=="W-ACCESS-MARK"]')), 0)
                self.assertEqual(len(doc.modelspace().query('LWPOLYLINE[layer=="W-AFTER-CUT"]')), 0)
                self.assertEqual(len(doc.modelspace().query('DIMENSION')), 2)

    def test_widened_panels_include_stud_but_opening_and_cover_use_clear_width(self):
        p = widened()
        before = copy.deepcopy(p)
        cuts = cut_lists(p)
        self.assertEqual([(r['width'], r['height']) for r in cuts['cardboard']],
                         [(13, 15), (13, 12), (13, 12)])
        self.assertEqual([(r['nominal_width'], r['nominal_height']) for r in cuts['cardboard']],
                         [(12, 14), (12, 11), (13, 12)])
        self.assertTrue(all(r['margins']['right'] == 0 for r in cuts['cardboard']))
        self.assertEqual(p, before)
        for key, value in {'opening_y': 14, 'opening_height': 10, 'cover_overlap': 1}.items():
            p['measurements'][key] = {'value': value, 'status': 'measured', 'source': 'Synthetic field'}
        g = geometry(p)
        self.assertEqual(g['opening'], {'x': 0, 'y': 14, 'width': 11, 'height': 10})
        self.assertEqual([(r['width'], r['height']) for r in g['pieces']], [(12, 14), (12, 11)])
        self.assertEqual((g['cover']['width'], g['cover']['height']), (13, 12))
        self.assertEqual(g['fixed_area'], 300 / 144)
        self.assertEqual(g['cover_area'], 156 / 144)
        self.assertEqual([(r['width'], r['height']) for r in cut_lists(p)['drywall']],
                         [(12, 14), (12, 11), (13, 12)])
        p['measurements']['opening_x'] = {'value': 1, 'status': 'measured', 'source': 'Synthetic field'}
        p['measurements']['opening_width'] = {'value': 11, 'status': 'measured', 'source': 'Synthetic field'}
        self.assertEqual(geometry(p)['status'], 'invalid')  # Ends inside the stud.

    def test_invalid_per_edge_margins_and_stud_landing_are_rejected(self):
        for value in (-1, float('nan'), 12):
            p = widened()
            p['repair_strategy']['right_stud_landing']['value'] = value
            with self.assertRaises(ValueError):
                validate(p)
        for margins in ({'right': 0}, {'left': 1, 'right': -1, 'top': 1, 'bottom': 1}):
            p = widened()
            p['mockup_study']['tape_margins'] = margins
            with self.assertRaises(ValueError):
                validate(p)

    @unittest.skipUnless(importlib.util.find_spec('ezdxf') and importlib.util.find_spec('ifcopenshell'), 'Optional drawing runtime')
    def test_package_is_stable_across_process_hash_seeds(self):
        code = (
            "import hashlib,json,sys; from workbench.cut_package import build_package; "
            "data,_=build_package(json.load(sys.stdin)); print(hashlib.sha256(data).hexdigest())"
        )
        fingerprints = []
        for seed in ('1', '2', '3'):
            result = subprocess.run(
                [sys.executable, '-c', code], input=json.dumps(staged()),
                text=True, capture_output=True, check=True,
                env={**os.environ, 'PYTHONHASHSEED': seed},
            )
            fingerprints.append(result.stdout.strip())
        self.assertEqual(len(set(fingerprints)), 1)

    def test_cardboard_tape_margins_leave_access_edges_and_drywall_unchanged(self):
        p = staged()
        before = copy.deepcopy(p)
        cuts = cut_lists(p)
        self.assertEqual([(r['width'], r['height']) for r in cuts['cardboard']], [(11, 15), (11, 14), (11, 10)])
        lower, upper, cover = cuts['cardboard']
        self.assertEqual((lower['nominal_width'], lower['nominal_height']), (9, 14))
        self.assertEqual((upper['nominal_width'], upper['nominal_height']), (9, 13))
        self.assertEqual(lower['margins']['top'], 0)
        self.assertEqual(upper['margins']['bottom'], 0)
        self.assertEqual(sum(cover['margins'].values()), 0)
        self.assertEqual(cover['status'], 'proposed')
        self.assertEqual(cuts['drywall'][0]['width'], 9)
        self.assertIsNone(cuts['drywall'][0]['height'])
        self.assertTrue(all(row['status'] == 'unknown' for row in cuts['drywall']))
        self.assertEqual(p, before)

    def test_saved_design_updates_override_study_and_regenerate_drawing_sizes(self):
        p = staged()
        for key, value in {'opening_y': 10, 'opening_height': 12, 'cover_overlap': 0.75}.items():
            p['measurements'][key] = {'value': value, 'status': 'measured', 'source': 'Synthetic field choice'}
        cuts = cut_lists(p)
        self.assertEqual([(r['width'], r['height']) for r in cuts['drywall']], [(9, 10), (9, 13), (10.5, 13.5)])
        self.assertEqual([(r['width'], r['height']) for r in cuts['cardboard']], [(11, 11), (11, 14), (10.5, 13.5)])
        self.assertTrue(all(not row['study_inputs'] for row in cuts['cardboard']))
        p['mockup_study']['tape_overlap'] = 2
        revised = cut_lists(p)
        self.assertEqual(revised['drywall'], cuts['drywall'])
        self.assertEqual((revised['cardboard'][0]['width'], revised['cardboard'][0]['height']), (13, 12))

    def test_invalid_study_or_layout_cannot_emit_negative_cut_dimensions(self):
        p = staged()
        p['mockup_study']['tape_overlap'] = -1
        with self.assertRaises(ValueError):
            validate(p)
        p = staged()
        p['measurements']['opening_y'] = {'value': 33, 'status': 'proposed', 'source': 'Bad combination'}
        self.assertTrue(all(r['status'] == 'invalid' for r in cut_lists(p)['cardboard']))
        self.assertTrue(all(r['width'] is None for r in cut_lists(p)['cardboard']))

    def test_report_csv_and_json_include_the_same_saved_cut_list(self):
        p = staged()
        with tempfile.TemporaryDirectory() as temp:
            write_report(p, temp, SEED)
            out = Path(temp)
            report = json.loads((out / 'report.json').read_text())
            self.assertEqual(report['cut_lists'], cut_lists(p))
            rows = list(csv.DictReader(io.StringIO((out / 'cut-list.csv').read_text())))
            lower = next(r for r in rows if r['stage'] == 'cardboard' and r['id'] == 'repair-bottom')
            self.assertEqual((lower['width'], lower['height'], lower['margin_top']), ('11', '15', '0'))
            unknown = next(r for r in rows if r['stage'] == 'drywall' and r['id'] == 'repair-bottom')
            self.assertEqual(unknown['height'], 'TBD')
            manifest = json.loads((out / 'manifest.json').read_text())
            self.assertEqual(manifest['artifacts']['cut-list.csv'], hashlib.sha256((out / 'cut-list.csv').read_bytes()).hexdigest())

    @unittest.skipUnless(importlib.util.find_spec('ezdxf') and importlib.util.find_spec('ifcopenshell'), 'Optional drawing runtime')
    def test_existing_renderer_package_has_inch_cut_outlines_marks_dimensions_and_hashes(self):
        import ezdxf

        from workbench.cut_package import build_package

        p = widened()
        archive, metadata = build_package(p)
        same, same_metadata = build_package(p)
        self.assertEqual(archive, same)
        self.assertEqual(metadata, same_metadata)
        restored, _ = build_package(json.loads(json.dumps(p, sort_keys=True)))
        self.assertEqual(archive, restored)
        self.assertEqual(len(metadata['drawings']), 3)  # No guessed drywall DXFs.
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            manifest = json.loads(package.read('manifest.json'))
            self.assertIn('inventory.csv', manifest['artifacts'])
            self.assertIn('inventory.md', manifest['artifacts'])
            self.assertEqual(len([r for r in manifest['omitted'] if r['stage'] == 'drywall']), 3)
            for name, expected in manifest['artifacts'].items():
                self.assertEqual(hashlib.sha256(package.read(name)).hexdigest(), expected)
            for row in metadata['drawings']:
                doc = ezdxf.read(io.StringIO(package.read(row['files']['dxf']).decode()))
                self.assertEqual(doc.units, ezdxf.units.IN)
                self.assertFalse(doc.audit().has_errors)
                self.assertEqual(len(doc.modelspace().query('DIMENSION')), 2)
                outer = doc.modelspace().query('LWPOLYLINE[layer=="W-CUT"]')[0]
                points = list(outer.get_points('xy'))
                self.assertEqual(max(pt[0] for pt in points)-min(pt[0] for pt in points), row['width'])
                self.assertEqual(max(pt[1] for pt in points)-min(pt[1] for pt in points), row['height'])
                marks = doc.modelspace().query('LWPOLYLINE[layer=="W-DRYWALL-MARK"]')
                self.assertEqual(len(marks), 0 if row['id'] == 'temporary-cover' else 1)
                if marks:
                    mark = list(marks[0].get_points('xy'))
                    self.assertEqual(min(pt[0] for pt in mark)-min(pt[0] for pt in points), 1)
                    self.assertEqual(max(pt[0] for pt in points)-max(pt[0] for pt in mark), 0)
                    if row['id'] == 'repair-bottom':
                        self.assertEqual(max(pt[1] for pt in mark), max(pt[1] for pt in points))
                    else:
                        self.assertEqual(min(pt[1] for pt in mark), min(pt[1] for pt in points))
                ET.fromstring(package.read(row['files']['svg']))
        for key, value in {'opening_y': 14, 'opening_height': 8, 'cover_overlap': 1}.items():
            p['measurements'][key] = {'value': value, 'status': 'proposed', 'source': 'Synthetic design selected'}
        _, selected = build_package(p)
        self.assertEqual(len([r for r in selected['drawings'] if r['stage'] == 'drywall']), 3)


if __name__ == '__main__':
    unittest.main()
