import copy
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from workbench.model import digest, load, takeoff, validate
from workbench.report import write_report
from workbench.schedule import morning, morning_markdown

ROOT = Path(__file__).resolve().parents[1]


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.p = load(ROOT / "tests/fixtures/project.json")
        self.item = dict(
            id="knife", title="Existing knife", status="confirmed", minimum_quantity=1,
            exact_quantity=None, unit="each", capabilities=["score_drywall"],
            evidence=[dict(kind="field_use", source="Synthetic owner report")], notes="Used",
        )
        self.p["inventory"] = [self.item]
        self.p["bom"][0]["inventory_links"] = [
            dict(inventory_id="knife", note="Availability does not establish specification fit")
        ]

    def test_availability_evidence_does_not_invent_stock_or_buy_counts(self):
        before = digest(self.p)
        validate(self.p)
        row = takeoff(self.p)[0]
        self.assertIn("CONFIRMED: Existing knife", row["inventory_review"])
        self.assertIsNone(row["to_buy"])
        self.assertIsNone(row["on_hand"])
        self.assertEqual(digest(self.p), before)

    def test_not_audited_is_distinct_from_explicit_absence(self):
        self.item.update(status="unknown", minimum_quantity=None, exact_quantity=None)
        validate(self.p)
        self.item.update(status="not_owned")
        with self.assertRaisesRegex(ValueError, "explicit zero"):
            validate(self.p)
        self.item.update(minimum_quantity=0, exact_quantity=0)
        validate(self.p)
        self.item.update(status="unknown")
        with self.assertRaisesRegex(ValueError, "counted absence"):
            validate(self.p)

    def test_bad_counts_evidence_and_bom_links_are_rejected(self):
        for change in (dict(minimum_quantity=True), dict(exact_quantity=-1),
                       dict(exact_quantity=0), dict(evidence=[]), dict(status="assumed")):
            p = copy.deepcopy(self.p)
            p["inventory"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate(p)
        self.p["bom"][0]["inventory_links"][0]["inventory_id"] = "missing"
        with self.assertRaisesRegex(ValueError, "existing item"):
            validate(self.p)

    def test_inventory_export_is_source_bound_and_csv_text_is_escaped(self):
        self.item["title"] = "=unsafe spreadsheet formula"
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            write_report(self.p, out, ROOT / "tests/fixtures/project.json")
            rows = list(csv.DictReader(io.StringIO((out / "inventory.csv").read_text())))
            self.assertEqual(rows[0]["exact_quantity"], "TBD")
            self.assertTrue(rows[0]["title"].startswith("'="))
            report = json.loads((out / "report.json").read_text())
            self.assertEqual(report["inventory"], self.p["inventory"])
            manifest = json.loads((out / "manifest.json").read_text())
            self.assertEqual(manifest["source_sha256"], digest(self.p))
            self.assertIn("inventory.csv", manifest["artifacts"])

    def test_unplanned_actuals_do_not_invent_date_or_estimate_accuracy(self):
        self.p["schedule"]["unplanned_time_log"] = [dict(
            id="field-work", task_id="survey", date=None, reported_date="2026-11-21",
            minutes=20, evidence="Synthetic report, date of work unspecified",
        )]
        validate(self.p)
        result = morning(self.p, "2026-11-21")
        self.assertEqual(result["actual_minutes_total"], 20)
        self.assertEqual(result["undated_actual_minutes"], 20)
        self.assertEqual(result["actual_minutes_today"], 0)
        self.assertEqual(result["planned_minutes"], 120)
        self.assertIn("Work date unconfirmed", morning_markdown(self.p))
        self.p["schedule"]["unplanned_time_log"][0]["date"] = "2026-11-21"
        validate(self.p)
        result = morning(self.p, "2026-11-21")
        self.assertEqual(result["actual_minutes_today"], 20)
        self.assertEqual(result["undated_actual_minutes"], 0)
        self.assertLessEqual(result["planned_minutes"], 100)


if __name__ == "__main__":
    unittest.main()
