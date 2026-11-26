import copy
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from test_cuts import rectangular_phase

from workbench.cut_package import build_package
from workbench.model import digest, load
from workbench.review import agrees, decode, encoded, read_package, review_package, sha
from workbench.review_changes import apply_change, preview_change, propose_change
from workbench.review_demo import mutate_package, run_demo, zip_files


@unittest.skipUnless(importlib.util.find_spec('ezdxf'), 'Optional CAD runtime')
class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = rectangular_phase()
        cls.archive, _ = build_package(cls.project)

    def failures(self, report, rule=None):
        return [f for f in report["findings"] if f["result"] == "fail"
                and (rule is None or f["rule"] == rule)]

    def repackage(self, edit):
        files = dict(read_package(self.archive).files)
        edit(files)
        manifest = decode(files["manifest.json"])
        manifest["artifacts"] = {name: sha(data) for name, data in files.items()
                                  if name != "manifest.json"}
        files["manifest.json"] = encoded(manifest)
        return zip_files(files)

    def request(self, project=None):
        project = copy.deepcopy(project or self.project)
        project["measurements"]["patch_height"]["value"] = 39
        report = review_package(project, self.archive)
        finding = next(f for f in report["findings"] if f["rule"] == "REV-001")
        return project, propose_change(project, report, finding["occurrence_id"], "patch_height",
                                        977.9, "mm", "Synthetic reviewer request")

    def test_unchanged_supported_artifacts_pass_without_approving_field(self):
        before = copy.deepcopy(self.project)
        report = review_package(self.project, self.archive)
        self.assertEqual(self.failures(report), [])
        self.assertGreater(report["summary"]["unknown"], 0)
        supported = [f for f in report["findings"] if f["rule"] == "DXF-001"
                     and f["result"] == "pass"]
        self.assertEqual({f["part_id"] for f in supported}, {"repair-top", "repair-bottom"})
        self.assertTrue(all("handle:" in f["evidence"][0]["locator"] for f in supported))
        self.assertEqual(self.project, before)

    def test_valid_historical_archive_is_stale_and_dependent_rules_abstain(self):
        project = copy.deepcopy(self.project)
        project["measurements"]["patch_height"]["value"] = 39
        report = review_package(project, self.archive)
        self.assertEqual([f["rule"] for f in self.failures(report)], ["REV-001"])
        self.assertTrue(all(f["result"] in {"unknown", "not_applicable"}
                            for f in report["findings"] if f["rule"] in {"CUT-001", "DXF-001"}))

    def test_rehashed_csv_dimension_and_dxf_outline_fail_semantically(self):
        for defect, rule in (("csv", "CUT-001"), ("dxf", "DXF-001")):
            with self.subTest(defect=defect):
                data = mutate_package(self.archive, defect)
                self.assertFalse(read_package(data).errors)
                report = review_package(self.project, data)
                failed = self.failures(report)
                self.assertEqual([(f["rule"], f["part_id"]) for f in failed], [(rule, "repair-top")])
                self.assertEqual(failed[0]["expected"]["height"], 13.75)
                self.assertEqual(failed[0]["observed"]["height"], 14.75)

    def test_hash_failure_prevents_semantic_passes(self):
        report = review_package(self.project, mutate_package(self.archive, "csv", rehash=False))
        self.assertEqual([f["rule"] for f in self.failures(report)], ["PKG-001"])
        self.assertTrue(all(f["result"] != "pass" for f in report["findings"]
                            if f["rule"] in {"CUT-001", "DXF-001"}))

    def test_duplicate_and_orphan_part_references_fail(self):
        for orphan in (False, True):
            def edit(files):
                cuts = decode(files["cut-lists.json"])
                cuts["drywall"].append({**cuts["drywall"][0],
                                         "id": "orphan" if orphan else cuts["drywall"][0]["id"]})
                files["cut-lists.json"] = encoded(cuts)
            report = review_package(self.project, self.repackage(edit))
            self.assertEqual(self.failures(report)[0]["rule"], "PKG-001")

    def test_missing_drawings_and_wrong_units_fail(self):
        def missing(files):
            del files["drawings/drywall-repair-top.dxf"]
        report = review_package(self.project, self.repackage(missing))
        self.assertTrue(self.failures(report, "PKG-001"))
        def units(files):
            manifest = decode(files["manifest.json"])
            manifest["units"] = "mm"
            files["manifest.json"] = encoded(manifest)
        self.assertTrue(self.failures(review_package(self.project, self.repackage(units)), "PKG-001"))

    def test_duplicate_csv_rows_and_nonfinite_values_fail(self):
        def duplicate(files):
            rows = files["cut-list.csv"].decode().splitlines()
            files["cut-list.csv"] = ("\n".join(rows + [rows[1]]) + "\n").encode()
        report = review_package(self.project, self.repackage(duplicate))
        self.assertTrue(self.failures(report, "CUT-001"))
        def nonfinite(files):
            text = files["cut-list.csv"].decode().replace("12.5,13.75", "NaN,13.75")
            files["cut-list.csv"] = text.encode()
        self.assertTrue(self.failures(review_package(self.project, self.repackage(nonfinite)), "CUT-001"))

    def test_tolerance_boundaries(self):
        for observed, expected in ((13.7509, True), (13.751, True), (13.7511, False)):
            self.assertEqual(agrees(13.75, observed), expected)
        for bad in (True, "NaN", "Infinity"):
            with self.assertRaises(ValueError):
                agrees(1, bad)

    def test_translated_rectangle_passes_bowtie_bulge_and_wrong_dxf_units_fail(self):
        import ezdxf
        for kind in ("translate", "bowtie", "bulge", "units", "duplicate"):
            def edit(files):
                name = "drawings/drywall-repair-top.dxf"
                doc = ezdxf.read(io.StringIO(files[name].decode()))
                line = doc.modelspace().query('LWPOLYLINE[layer=="W-CUT"]')[0]
                if kind == "translate":
                    line.translate(12, -3, 0)
                elif kind == "bowtie":
                    points = list(line.get_points("xy"))
                    line.set_points([points[i] for i in (0, 2, 1, 3)], format="xy")
                elif kind == "bulge":
                    points = list(line.get_points())
                    points[0] = (*points[0][:4], 1)
                    line.set_points(points)
                elif kind == "duplicate":
                    doc.modelspace().add_entity(line.copy())
                else:
                    doc.units = ezdxf.units.MM
                out = io.StringIO()
                doc.write(out)
                files[name] = out.getvalue().encode()
            with self.subTest(kind=kind):
                failed = self.failures(review_package(self.project, self.repackage(edit)), "DXF-001")
                self.assertEqual(bool(failed), kind != "translate")

    def test_unsafe_duplicate_and_oversized_archives_are_rejected(self):
        for member in ("../project.json", "/project.json", "a\\b", "C:/x"):
            with self.assertRaises(ValueError):
                read_package(zip_files({member: b"x"}))
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as z:
            z.writestr("manifest.json", b"{}")
            z.writestr("manifest.json", b"{}")
        with self.assertRaises(ValueError):
            read_package(buffer.getvalue())
        with patch("workbench.review.MAX_BYTES", 10):
            with self.assertRaises(ValueError):
                read_package(self.archive)
        with self.assertRaises(ValueError):
            decode(b'{"id":1,"id":2}')

    def test_reports_are_deterministic_across_processes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "project.json").write_bytes(encoded(self.project))
            (root / "package.zip").write_bytes(self.archive)
            code = ("from pathlib import Path; from workbench.model import load; "
                    "from workbench.review import encoded,review_package; "
                    f"print(encoded(review_package(load({str(root / 'project.json')!r}), "
                    f"Path({str(root / 'package.zip')!r}).read_bytes())).decode())")
            outputs = [subprocess.check_output([sys.executable, "-c", code],
                                               env={**os.environ, "PYTHONHASHSEED": seed})
                       for seed in ("1", "2")]
            self.assertEqual(*outputs)

    def test_request_preview_is_proposed_and_does_not_mutate(self):
        project, request = self.request()
        original = copy.deepcopy(project)
        result = preview_change(project, request)
        self.assertAlmostEqual(result["measurements"]["patch_height"]["value"], 38.5)
        self.assertEqual(result["measurements"]["patch_height"]["status"], "proposed")
        self.assertEqual(result["revision"], project["revision"])
        self.assertEqual(project, original)
        self.assertEqual(result["issues"], original["issues"])

    def test_missing_cad_runtime_is_unknown_and_modified_reports_are_rejected(self):
        with patch("workbench.review.rectangle", side_effect=ImportError("CAD unavailable")):
            report = review_package(self.project, self.archive)
        checks = [f for f in report["findings"] if f["rule"] == "DXF-001"
                  and f["part_id"] in {"repair-top", "repair-bottom"} and f["stage"] == "drywall"]
        self.assertTrue(all(f["result"] == "unknown" for f in checks))
        report["revision"] += 1
        with self.assertRaises(ValueError):
            propose_change(self.project, report, checks[0]["occurrence_id"], "patch_height", 39,
                           "in", "Synthetic request")

    def test_cli_failure_status_and_input_collision_guard(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "review.json"
            source.write_bytes(encoded(self.project))
            archive = root / "package.zip"
            archive.write_bytes(mutate_package(self.archive, "csv"))
            before = source.read_bytes()
            command = [sys.executable, "-m", "workbench", "--project", str(source),
                       "review-package", str(archive), "--out"]
            result = subprocess.run(command + [str(root)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("must not overwrite", result.stderr)
            self.assertEqual(source.read_bytes(), before)
            result = subprocess.run(command + [str(root / "out")], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertTrue((root / "out/review.md").exists())

    def test_stale_tampered_or_invalid_request_rejected(self):
        project, request = self.request()
        stale = copy.deepcopy(project)
        stale["measurements"]["patch_height"]["value"] = 40
        with self.assertRaises(ValueError):
            preview_change(stale, request)
        request["value"] = 42
        with self.assertRaises(ValueError):
            preview_change(project, request)

    def test_acceptance_required_and_correction_revalidates_with_history(self):
        project, request = self.request()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "project.json"
            source.write_bytes(encoded(project))
            before = source.read_bytes()
            with self.assertRaises(ValueError):
                apply_change(source, request, root / "operation", "Synthetic reviewer")
            self.assertEqual(source.read_bytes(), before)
            result = apply_change(source, request, root / "operation", "Synthetic reviewer", True)
            self.assertEqual(result["status"], "complete")
            self.assertEqual(result["revalidation_summary"]["fail"], 0)
            self.assertGreater(result["revalidation_summary"]["unknown"], 0)
            self.assertEqual(load(source)["revision"], project["revision"] + 1)
            self.assertEqual(load(source)["issues"], project["issues"])
            self.assertEqual(decode((root / "operation/before-project.json").read_bytes()), project)
            with self.assertRaises(ValueError):
                apply_change(source, request, root / "replay", "Synthetic reviewer", True)

    def test_post_save_failure_retains_recovery_journal(self):
        project, request = self.request()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "project.json"
            source.write_bytes(encoded(project))
            with patch("workbench.cut_package.build_package", side_effect=[(b"preflight", {}), OSError("Disk unavailable")]):
                with self.assertRaises(OSError):
                    apply_change(source, request, root / "operation", "Synthetic reviewer", True)
            journal = decode((root / "operation/correction.json").read_bytes())
            self.assertEqual(journal["status"], "incomplete")
            self.assertEqual(journal["after_sha256"], digest(load(source)))
            self.assertEqual(decode((root / "operation/before-project.json").read_bytes()), project)

    def test_pre_save_failure_keeps_source_unchanged(self):
        project, request = self.request()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "project.json"
            source.write_bytes(encoded(project))
            before = source.read_bytes()
            with patch("workbench.model.atomic_write", side_effect=OSError("Source unavailable")):
                with self.assertRaises(OSError):
                    apply_change(source, request, root / "operation", "Synthetic reviewer", True)
            self.assertEqual(source.read_bytes(), before)
            journal = decode((root / "operation/correction.json").read_bytes())
            self.assertEqual(journal["status"], "incomplete")
            self.assertNotIn("after_sha256", journal)

    def test_demo_preserves_source_and_bundles_all_evidence(self):
        frozen = Path(__file__).parent / "fixtures/review/residential-r49.json"
        before = frozen.read_bytes()
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "demo"
            reports = run_demo(frozen, destination)
            self.assertEqual(self.failures(reports["clean"]), [])
            self.assertEqual(self.failures(reports["corrected"]), [])
            for case, rule in (("csv", "CUT-001"), ("dxf", "DXF-001"), ("stale", "REV-001"),
                               ("integrity", "PKG-001")):
                self.assertEqual({f["rule"] for f in self.failures(reports[case])}, {rule})
            final = load(destination / "working-project.json")
            self.assertEqual(final["measurements"]["patch_height"]["value"], 38.5)
            self.assertEqual(final["issues"], load(frozen)["issues"])
            with zipfile.ZipFile(destination / "review-bundle.zip") as z:
                manifest = decode(z.read("bundle-manifest.json"))
                for name, expected in manifest["artifacts"].items():
                    self.assertEqual(sha(z.read(name)), expected)
                self.assertFalse(any(".history" in name for name in z.namelist()))
            self.assertTrue(decode((destination / "resolutions.json").read_bytes()))
        self.assertEqual(before, frozen.read_bytes())


if __name__ == "__main__":
    unittest.main()
