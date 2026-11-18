import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from workbench.handle import motion_study
from workbench.model import (
    access_check,
    digest,
    geometry,
    load,
    repair_envelope,
    save_revision,
    takeoff,
    validate,
)
from workbench.report import layout_svg, observation_lines, write_report

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "tests/fixtures/project.json"


def measured():
    p = load(SEED)
    # Synthetic independent case, NOT measurements of the owner's garage.
    values = dict(
        patch_width=24,
        patch_height=48,
        drywall_thickness=0.5,
        opening_x=6,
        opening_y=12,
        opening_width=12,
        opening_height=18,
        cover_overlap=1,
    )
    for key, value in values.items():
        p["measurements"][key] = dict(value=value, status="measured", source="Synthetic test")
    return p


class ProjectTests(unittest.TestCase):
    @staticmethod
    def handle_case():
        p = load(SEED)
        p["observations"] = [dict(
            id="lever-radius", subject="Synthetic radial reach", value=4, unit="in",
            status="measured", approximate=False, source="Synthetic tape",
            axis="radial_length_in_handle_rotation_plane",
        )]
        p["access"]["handle_motion"] = dict(
            radius_observation_id="lever-radius", open_clock=6, closed_clock=9,
            rotation="clockwise", source="Synthetic clock positions",
        )
        return p

    def test_handle_quarter_turn_is_local_reach_not_an_access_envelope(self):
        p = self.handle_case()
        validate(p)
        before = copy.deepcopy(p)
        study = motion_study(p)
        self.assertEqual(study["sweep_degrees"], 90)
        self.assertEqual(study["open_tip"], {"x": 0, "y": -4})
        self.assertEqual(study["closed_tip"], {"x": -4, "y": 0})
        self.assertEqual(study["relative_reach_bounds"],
                         dict(x_min=-4, x_max=0, y_min=-4, y_max=0))
        self.assertEqual(p, before)
        self.assertEqual(access_check(p)["status"], "unknown")
        self.assertTrue(all(e["box"] is None for e in p["access"]["envelopes"].values()))
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "report"
            write_report(p, out, SEED)
            ET.parse(out / "handle-study.svg")
            report = json.loads((out / "report.json").read_text())
            self.assertEqual(report["handle_motion"]["sweep_degrees"], 90)
            self.assertIn("handle-study.svg", (out / "preliminary.md").read_text())
            manifest = json.loads((out / "manifest.json").read_text())
            self.assertIn("handle-study.svg", manifest["artifacts"])

    def test_handle_bounds_include_arc_extrema_and_rotation_direction(self):
        p = self.handle_case()
        p["access"]["handle_motion"].update(open_clock=9, closed_clock=3)
        self.assertEqual(motion_study(p)["relative_reach_bounds"],
                         dict(x_min=-4, x_max=4, y_min=0, y_max=4))
        p["access"]["handle_motion"].update(
            open_clock=6, closed_clock=9, rotation="counterclockwise"
        )
        study = motion_study(p)
        self.assertEqual(study["sweep_degrees"], 270)
        self.assertEqual(study["relative_reach_bounds"],
                         dict(x_min=-4, x_max=4, y_min=-4, y_max=4))

    def test_handle_motion_rejects_invalid_evidence_and_clock_positions(self):
        self.assertEqual(motion_study(load(SEED)), {"status": "unknown"})
        for field, value in (
            ("radius_observation_id", "missing"), ("open_clock", True),
            ("open_clock", 0), ("closed_clock", 13), ("closed_clock", 6),
            ("rotation", "shortest"), ("source", ""),
        ):
            p = self.handle_case()
            p["access"]["handle_motion"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate(p)
        p = self.handle_case()
        p["observations"][0]["axis"] = "hand_width"
        with self.assertRaisesRegex(ValueError, "radial-length"):
            validate(p)

    def test_gross_envelope_does_not_require_or_fill_access_layout(self):
        p = measured()
        for key in ("opening_x", "opening_y", "opening_width", "opening_height", "cover_overlap"):
            p["measurements"][key] = dict(value=None, status="unknown", source="")
        p["measurements"]["patch_width"]["status"] = "proposed"
        before = copy.deepcopy(p)
        envelope = repair_envelope(p)
        self.assertEqual(envelope["status"], "proposed")
        self.assertEqual(envelope["gross_area_ft2_per_layer"], 8)
        self.assertEqual(envelope["edge_lengths_in"]["top"], 24)
        self.assertEqual(envelope["edge_lengths_in"]["left"], 48)
        self.assertEqual(p, before)
        self.assertEqual(geometry(p)["status"], "unknown")
        self.assertIsNone(takeoff(p)[0]["required"])
        self.assertEqual(access_check(p)["status"], "unknown")
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "report"
            write_report(p, out, SEED)
            ET.parse(out / "layout.svg")
            self.assertIn("PRELIMINARY REPAIR ENVELOPE", (out / "layout.svg").read_text())
            report = json.loads((out / "report.json").read_text())
            self.assertEqual(report["repair_envelope"]["gross_area_ft2_per_layer"], 8)
            self.assertIn("per modeled layer", (out / "preliminary.md").read_text())
            manifest = json.loads((out / "manifest.json").read_text())
            self.assertIn("preliminary.md", manifest["artifacts"])
        p["measurements"]["patch_height"] = dict(value=None, status="unknown", source="")
        self.assertEqual(repair_envelope(p), {"status": "unknown", "missing": ["patch_height"]})

    def test_gross_area_is_not_combined_fixed_and_overlapping_cover_area(self):
        p = measured()
        g, envelope = geometry(p), repair_envelope(p)
        self.assertGreater(g["fixed_area"] + g["cover_area"], envelope["gross_area_ft2_per_layer"])
        # Changing the access arrangement changes net quantities, not the outer footprint.
        p["measurements"]["opening_width"]["value"] = 10
        self.assertEqual(repair_envelope(p), envelope)
        self.assertNotEqual(geometry(p)["cover_area"], g["cover_area"])

    def test_field_references_and_site_context_keep_sixteenth_inch_precision(self):
        p = load(SEED)
        p["observations"] = [
            dict(
                id="depth",
                subject="Depth from drywall face",
                value=4.1875,
                unit="in",
                status="measured",
                approximate=True,
                source="Test report",
                reference_from="Drywall face",
                reference_to="Cavity depth limit",
                axis="depth_into_wall",
            )
        ]
        p["site_conditions"] = [
            dict(
                id="left-obstruction",
                subject="Left object",
                value="Slop sink; position only",
                source="Test report",
            )
        ]
        validate(p)
        self.assertIn("4.1875", "\n".join(observation_lines(p)))
        self.assertIn("Slop sink", "\n".join(observation_lines(p)))
        self.assertIn("slop sink left", layout_svg(p))
        self.assertEqual(access_check(p)["status"], "unknown")
        with tempfile.TemporaryDirectory() as temp:
            write_report(p, Path(temp) / "report", SEED)
            report = json.loads((Path(temp) / "report/report.json").read_text())
            self.assertEqual(report["project"]["observations"][0]["reference_from"], "Drywall face")
            self.assertEqual(report["project"]["access"]["obstacles"], [])
        p["site_conditions"][0]["source"] = ""
        with self.assertRaisesRegex(ValueError, "Site conditions"):
            validate(p)

    def test_existing_hole_observations_do_not_become_retained_access_dimensions(self):
        p = load(SEED)
        p["observations"] = [
            dict(
                id="current-width",
                subject="Existing full hole, stud to drywall edge",
                value=8.5,
                unit="in",
                status="measured",
                approximate=True,
                source="Test report",
            ),
            dict(
                id="straightened-width",
                subject="Proposed full repair boundary width",
                value=9,
                unit="in",
                status="proposed",
                approximate=True,
                source="Test proposal",
            ),
        ]
        p["measurements"]["patch_width"] = dict(value=9, status="proposed", source="Test candidate")
        p["measurements"]["patch_height"] = dict(
            value=35, status="proposed", source="Test candidate"
        )
        validate(p)
        self.assertIsNone(p["measurements"]["opening_width"]["value"])
        self.assertEqual(geometry(p)["status"], "unknown")
        self.assertTrue(all(b["required"] is None for b in takeoff(p)))
        lines = "\n".join(observation_lines(p))
        self.assertIn("8.5", lines)
        self.assertIn("approximate measured", lines)
        self.assertIn("approximate proposed", lines)
        p["observations"][0]["value"] = -8.5
        with self.assertRaises(ValueError):
            validate(p)

    def test_unmeasured_fixture_keeps_unknowns_and_does_not_invent_stock(self):
        p = load(SEED)
        self.assertEqual(geometry(p)["status"], "unknown")
        self.assertEqual(access_check(p)["status"], "unknown")
        self.assertTrue(
            all(line["required"] is None and line["to_buy"] is None for line in takeoff(p))
        )
        self.assertEqual([t["id"] for t in p["tasks"] if t["status"] == "done"], ["pipes"])

    def test_void_and_cover_are_separate_net_areas(self):
        g = geometry(measured())
        self.assertAlmostEqual(g["fixed_area"], 6.5)  # (24*48 - 12*18)/144
        self.assertAlmostEqual(g["cover_area"], 280 / 144)  # (12+2)*(18+2)
        self.assertEqual(sum(r["width"] * r["height"] for r in g["pieces"]), 936)
        self.assertEqual(g["cover"]["x"], 5)

    def test_staged_rectangles_exclude_later_sides_and_cover_the_full_gap(self):
        p = measured()
        p["repair_strategy"] = {
            "layout": "top_bottom_deferred_sides",
            "cover_supports": {"left": "shared_left_backer", "right": "existing_right_stud"},
            "source": "Synthetic staged repair",
        }
        validate(p)
        g = geometry(p)
        self.assertEqual(len(g["pieces"]), 2)
        self.assertEqual(g["fixed_area"], 5)  # 24*(48-18)/144
        self.assertEqual(g["side_infill_area"], 1.5)  # (24-12)*18/144
        self.assertEqual(g["cover_area"], 520 / 144)  # (24+2)*(18+2)
        self.assertEqual(g["opening"], dict(x=0, y=12, width=24, height=18))
        self.assertEqual(g["cover"]["x"], -1)
        self.assertEqual(g["support_status"], "unverified")
        p["bom"].append({**copy.deepcopy(p["bom"][0]), "id": "later-sides",
                         "basis": "side_infill_area", "phase": "later"})
        validate(p)
        self.assertEqual(takeoff(p)[-1]["required"], 1.5)
        self.assertIsNone(takeoff(p)[-1]["to_buy"])
        for key in ("opening_width", "opening_x"):
            p["measurements"][key] = dict(value=None, status="unknown", source="")
        validate(p)
        initial = geometry(p)
        self.assertEqual(initial["pieces"], g["pieces"])
        self.assertEqual(initial["cover"], g["cover"])
        self.assertIsNone(initial["side_infill_area"])
        self.assertIsNone(initial["future_opening"])
        self.assertEqual(takeoff(p)[0]["required"], 5)
        self.assertIsNone(takeoff(p)[-1]["required"])

    def test_staged_layout_rejects_missing_boards_and_unsupported_strategy(self):
        p = measured()
        p["repair_strategy"] = {
            "layout": "top_bottom_deferred_sides",
            "cover_supports": {"left": "shared_left_backer", "right": "existing_right_stud"},
            "source": "Synthetic staged repair",
        }
        p["measurements"]["opening_y"]["value"] = 0
        self.assertEqual(geometry(p)["status"], "invalid")
        p["repair_strategy"]["source"] = ""
        with self.assertRaisesRegex(ValueError, "Repair strategy"):
            validate(p)

    def test_layout_rejects_out_of_bounds_and_never_emits_negative_area(self):
        p = measured()
        p["measurements"]["opening_width"]["value"] = 30
        self.assertEqual(geometry(p)["status"], "invalid")
        self.assertIsNone(takeoff(p)[0]["required"])
        self.assertEqual(access_check(p)["status"], "conflict")
        p = measured()
        p["measurements"]["cover_overlap"]["value"] = 7
        self.assertEqual(geometry(p)["status"], "invalid")

    def test_inventory_does_not_double_subtract_used_stock(self):
        p = measured()
        line = p["bom"][3]
        line.update(required=20, on_hand=4, ordered=3, consumed=5, source="Test count")
        validate(p)
        row = takeoff(p)[3]
        self.assertEqual(row["remaining"], 15)
        self.assertEqual(row["to_buy"], 8)
        line["on_hand"] = None
        self.assertIsNone(takeoff(p)[3]["to_buy"])

    def test_access_separates_opening_fit_and_actual_approach_conflicts(self):
        p = measured()
        box = dict(x=7, y=13, z=-2, width=10, height=16, depth=5)
        for envelope in p["access"]["envelopes"].values():
            envelope.update(box=copy.deepcopy(box), source="Synthetic swept envelope")
        self.assertEqual(access_check(p)["status"], "unknown")  # survey not done
        p["access"].update(survey_status="complete", survey_evidence="Synthetic survey")
        self.assertEqual(access_check(p)["status"], "preliminary_fit")
        p["access"]["obstacles"].append(
            dict(id="pvc", source="Test", box=dict(x=17, y=15, z=0, width=2, height=10, depth=5))
        )
        self.assertEqual(access_check(p)["status"], "conflict")  # touching edge counts
        p["access"]["obstacles"][0]["box"]["z"] = 50
        self.assertEqual(access_check(p)["status"], "preliminary_fit")  # depth separates
        p["access"]["envelopes"]["operation"]["box"]["x"] = 0
        result = access_check(p)
        self.assertIn("projection", result["checks"][0]["reasons"][0])

    def test_panel_removal_is_swept_outside_not_squeezed_through_opening(self):
        p = measured()
        envelope = p["access"]["envelopes"]["panel_removal"]
        envelope.update(box=dict(x=5, y=11, z=0.5, width=14, height=20, depth=20), source="Test")
        result = access_check(p)["checks"][2]
        self.assertEqual(result["reasons"], [])
        self.assertEqual(result["status"], "unknown")  # still needs survey

    def test_schema_rejects_bad_references_cycles_and_unjustified_completion(self):
        p = measured()
        p["tasks"][1]["depends_on"] = ["finish"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            validate(p)
        p = measured()
        p["bom"][0]["task_ids"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "reference"):
            validate(p)
        p = measured()
        p["tasks"][1].update(status="done", evidence="")
        with self.assertRaisesRegex(ValueError, "evidence"):
            validate(p)

    def test_cli_revisions_mm_conversion_dependency_blocking_and_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "project.json"
            path.write_bytes(SEED.read_bytes())

            def cli(*args):
                return subprocess.run(
                    [sys.executable, "-m", "workbench", "--project", str(path), *args],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )

            r = cli("measure", "patch_width", "609.6", "--unit", "mm", "--source", "Test tape")
            self.assertEqual(r.returncode, 0, r.stderr)
            p = load(path)
            self.assertAlmostEqual(p["measurements"]["patch_width"]["value"], 24)
            self.assertEqual(p["revision"], load(SEED)["revision"] + 1)
            self.assertEqual(p["history"][-1]["previous_sha256"], digest(load(SEED)))
            self.assertEqual(len(list((Path(temp) / ".history").glob("*.json"))), 1)
            before = path.read_bytes()
            r = cli("task", "patch", "done", "--evidence", "Cannot bypass prerequisites")
            self.assertEqual(r.returncode, 2)
            self.assertEqual(path.read_bytes(), before)
            r = cli("task", "survey", "done", "--evidence", "Synthetic measurements complete")
            self.assertEqual(r.returncode, 0, r.stderr)
            r = cli(
                "issue",
                "wall-assembly",
                "--status",
                "resolved",
                "--evidence",
                "Synthetic determination",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            r = cli("task", "wall", "done", "--evidence", "Synthetic compatible assembly recorded")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(load(path)["revision"], load(SEED)["revision"] + 4)

    def test_invalid_save_preserves_source_and_stale_edit_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "project.json"
            path.write_bytes(SEED.read_bytes())
            old = load(path)
            new = copy.deepcopy(old)
            new["measurements"]["patch_width"] = dict(value=-1, status="measured", source="Bad")
            with self.assertRaises(ValueError):
                save_revision(path, old, new, "bad", "Test")
            self.assertEqual(digest(load(path)), digest(old))
            new = copy.deepcopy(old)
            save_revision(path, old, new, "test", "Test")
            with self.assertRaisesRegex(ValueError, "changed"):
                save_revision(path, old, new, "stale", "Test")

    def test_reports_are_deterministic_hash_bound_and_svg_is_valid(self):
        for p in (load(SEED), measured()):
            with tempfile.TemporaryDirectory() as temp:
                out = Path(temp) / "report"
                write_report(p, out, SEED)
                first = {f.name: f.read_bytes() for f in out.iterdir()}
                write_report(p, out, SEED)
                self.assertEqual(first, {f.name: f.read_bytes() for f in out.iterdir()})
                ET.parse(out / "layout.svg")
                report = json.loads((out / "report.json").read_text())
                self.assertEqual(report["source_sha256"], digest(p))
                self.assertIn("TBD", (out / "bom.csv").read_text())

    def test_nonfinite_and_boolean_dimensions_are_rejected(self):
        for value in (float("nan"), float("inf"), True, -1):
            p = measured()
            p["measurements"]["patch_width"]["value"] = value
            with self.assertRaises(ValueError):
                validate(p)


@unittest.skipUnless(
    importlib.util.find_spec("ifcopenshell"), "Optional repository IFC runtime unavailable"
)
class IFCTests(unittest.TestCase):
    def test_real_ifc_geometry_has_opening_separate_cover_and_stable_ids(self):
        import ifcopenshell
        import ifcopenshell.geom

        from workbench.ifc import export_ifc

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "repair.ifc"
            p = measured()
            export_ifc(p, path)
            model = ifcopenshell.open(path)
            plates = model.by_type("IfcPlate")
            self.assertEqual(len(plates), 5)
            ids = {plate.Tag: plate.GlobalId for plate in plates}
            settings = ifcopenshell.geom.settings()
            settings.set(settings.USE_WORLD_COORDS, True)
            for plate in plates:
                shape = ifcopenshell.geom.create_shape(settings, plate)
                vertices = shape.geometry.verts
                bounds = [(min(vertices[i::3]), max(vertices[i::3])) for i in range(3)]
                if plate.Tag == "temporary-cover":
                    self.assertAlmostEqual(bounds[0][0], 5 * 0.0254)
                    self.assertAlmostEqual(bounds[0][1], 19 * 0.0254)
                    self.assertAlmostEqual(bounds[1][0], -0.5 * 0.0254)
                    self.assertAlmostEqual(bounds[2][0], 11 * 0.0254)
                    self.assertAlmostEqual(bounds[2][1], 31 * 0.0254)
                else:
                    # No fixed plate contains the rough-opening center in elevation.
                    self.assertFalse(
                        bounds[0][0] < 12 * 0.0254 < bounds[0][1]
                        and bounds[2][0] < 21 * 0.0254 < bounds[2][1]
                    )
            p["measurements"]["patch_height"]["value"] = 50
            export_ifc(p, path)
            revised = ifcopenshell.open(path)
            self.assertEqual(
                ids, {plate.Tag: plate.GlobalId for plate in revised.by_type("IfcPlate")}
            )

    def test_no_placeholder_ifc_without_measurements(self):
        from workbench.ifc import export_ifc

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "repair.ifc"
            with self.assertRaisesRegex(ValueError, "needs a valid"):
                export_ifc(load(SEED), path)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
