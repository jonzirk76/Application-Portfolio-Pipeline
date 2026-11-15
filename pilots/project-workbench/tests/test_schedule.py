import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from workbench.model import digest, load, validate
from workbench.schedule import morning, morning_markdown

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "tests/fixtures/project.json"


class ScheduleTests(unittest.TestCase):
    def test_two_one_hour_scopes_and_conditional_successor_without_mutation(self):
        p = load(SEED)
        before = digest(p)
        m = morning(p)
        self.assertEqual(m["planned_minutes"], 120)
        self.assertEqual([s["id"] for s in m["plans"]], ["measure-wall", "measure-access"])
        self.assertEqual(m["plans"][1]["conditional_on"], ["measure-wall"])
        self.assertEqual(m["waiting"][0]["id"], "inventory-stock")
        self.assertIsNone(m["date"])
        self.assertIsNone(m["actual_minutes_today"])
        self.assertEqual(digest(p), before)

    def test_plan_dependencies_are_topological_even_when_input_is_reordered(self):
        p = load(SEED)
        p["schedule"]["plans"][:2] = list(reversed(p["schedule"]["plans"][:2]))
        self.assertEqual([s["id"] for s in morning(p)["plans"]], ["measure-wall", "measure-access"])

    def test_blocking_issue_leaves_inventory_as_available_alternative(self):
        p = load(SEED)
        p["issues"].append(
            dict(
                id="no-access",
                title="Space unavailable",
                status="open",
                blocks=["survey"],
                evidence="Test",
                resolution="",
            )
        )
        self.assertEqual([s["id"] for s in morning(p)["plans"]], ["inventory-stock"])
        self.assertIn("Issue no-access", morning(p)["waiting"][0]["reasons"])
        p["schedule"]["plans"][0]["resolves_issue_ids"] = ["no-access"]
        validate(p)
        self.assertEqual(len(morning(p)["plans"]), 2)
        self.assertEqual(p["issues"][-1]["status"], "open")  # proposing resolution changes no issue

    def test_linked_task_prerequisites_are_never_assumed_complete(self):
        p = load(SEED)
        p["schedule"]["plans"][0]["task_ids"] = ["patch"]
        m = morning(p)
        self.assertEqual([s["id"] for s in m["plans"]], ["inventory-stock"])
        self.assertIn("Task preclose", m["waiting"][0]["reasons"])

    def test_dates_are_optional_future_dates_are_not_pulled_forward(self):
        p = load(SEED)
        p["schedule"]["plans"][0]["planned_date"] = "2026-11-17"
        self.assertEqual([s["id"] for s in morning(p, "2026-11-16")["plans"]], ["inventory-stock"])
        m = morning(p, "2026-11-18")
        self.assertEqual(len(m["plans"]), 2)  # carries forward with no late/deadline state
        self.assertEqual(p["schedule"]["plans"][0]["planned_date"], "2026-11-17")
        self.assertNotIn("deadline missed", morning_markdown(p, "2026-11-18"))

    def test_recorded_effort_uses_up_budget_and_overruns_do_not_make_it_negative(self):
        p = load(SEED)
        entry = dict(
            id="attempt",
            plan_id="measure-wall",
            date="2026-11-15",
            minutes=75,
            outcome="partial",
            evidence="Test",
            estimate_minutes=60,
            remaining_before_minutes=60,
            remaining_after_minutes=60,
        )
        p["schedule"]["time_log"].append(entry)
        validate(p)
        m = morning(p, "2026-11-15")
        self.assertEqual(m["actual_minutes_today"], 75)
        self.assertEqual(m["plans"], [])  # no 60 minute scope fits the 45 minute remainder
        self.assertEqual(m["unallocated_minutes"], 45)
        entry["minutes"] = 150
        self.assertEqual(morning(p, "2026-11-15")["unallocated_minutes"], 0)
        self.assertEqual(morning(p, "2026-11-16")["planned_minutes"], 120)

    def test_completed_and_deferred_plans_are_not_scheduled(self):
        p = load(SEED)
        first, second, third = p["schedule"]["plans"]
        first.update(status="done", remaining_minutes=0)
        third["status"] = "deferred"
        validate(p)
        m = morning(p)
        self.assertEqual([s["id"] for s in m["plans"]], [second["id"]])
        self.assertEqual(m["plans"][0]["conditional_on"], [])
        self.assertEqual(next(t for t in p["tasks"] if t["id"] == "survey")["status"], "todo")

    def test_validation_rejects_cycles_dates_references_and_invalid_minutes(self):
        for field, value in (
            ("estimate_minutes", 0),
            ("remaining_minutes", -1),
            ("estimate_minutes", float("nan")),
            ("remaining_minutes", True),
            ("task_ids", ["missing"]),
            ("depends_on", ["missing"]),
            ("planned_date", "2026-02-30"),
        ):
            with self.subTest(field=field, value=value):
                p = load(SEED)
                p["schedule"]["plans"][0][field] = value
                with self.assertRaises(ValueError):
                    validate(p)
        p = load(SEED)
        p["schedule"]["plans"][0]["depends_on"] = ["measure-access"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            validate(p)

    def test_older_records_without_scheduling_still_load(self):
        p = load(SEED)
        del p["schedule"]
        validate(p)
        self.assertEqual(morning(p)["plans"], [])

    def test_cli_partial_done_and_rescheduling_preserve_initial_estimate_and_task_state(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "project.json"
            path.write_bytes(SEED.read_bytes())

            def cli(*args):
                return subprocess.run(
                    [sys.executable, "-m", "workbench", "--project", str(path), *args],
                    cwd=ROOT,
                    text=True,
                    capture_output=True,
                )

            r = cli(
                "log-time",
                "measure-wall",
                "30",
                "--date",
                "2026-11-15",
                "--remaining",
                "30",
                "--evidence",
                "Partial test survey",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            p = load(path)
            self.assertEqual(morning(p, "2026-11-15")["planned_minutes"], 90)
            self.assertEqual(p["schedule"]["plans"][0]["estimate_minutes"], 60)
            r = cli(
                "log-time",
                "measure-wall",
                "40",
                "--date",
                "2026-11-15",
                "--outcome",
                "done",
                "--evidence",
                "Completed test scope",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            p = load(path)
            self.assertEqual(p["schedule"]["plans"][0]["status"], "done")
            self.assertEqual(morning(p, "2026-11-15")["actual_minutes_today"], 70)
            self.assertEqual(next(t for t in p["tasks"] if t["id"] == "survey")["status"], "todo")
            before = path.read_bytes()
            r = cli("plan", "measure-access", "--estimate", "20", "--source", "Bad rewrite")
            self.assertEqual(r.returncode, 2)
            self.assertEqual(path.read_bytes(), before)
            r = cli(
                "plan",
                "measure-access",
                "--remaining",
                "45",
                "--date",
                "2026-11-16",
                "--source",
                "Revised scope",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(load(path)["schedule"]["plans"][1]["estimate_minutes"], 60)
            self.assertIn("2026-11-16", cli("morning", "--date", "2026-11-16").stdout)
            r = cli(
                "plan",
                "new",
                "--title",
                "Practice",
                "--scope",
                "Small practice scope",
                "--deliverable",
                "Notes",
                "--tasks",
                "inventory",
                "--source",
                "Test",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(load(path)["schedule"]["plans"][-1]["remaining_minutes"], 60)


if __name__ == "__main__":
    unittest.main()
