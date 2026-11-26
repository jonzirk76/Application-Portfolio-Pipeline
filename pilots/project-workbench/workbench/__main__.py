"""Run with python3 -m workbench; JSON remains directly editable."""

import argparse
import copy
import json
import uuid
from pathlib import Path

from .model import MEASUREMENTS, STATES, access_check, geometry, load, save_revision, task_blockers
from .report import write_report
from .schedule import morning_markdown, scheduling


def record(rows, key):
    try:
        return next(row for row in rows if row["id"] == key)
    except StopIteration:
        raise ValueError(f"Unknown record ID: {key}") from None


def parser():
    p = argparse.ArgumentParser(
        description="Local physical-project model, progress, BOM and access checks"
    )
    p.add_argument("--project", type=Path, default=Path("projects/garage-wall/project.json"))
    commands = p.add_subparsers(dest="command", required=True)
    from .review_cli import add_commands

    add_commands(commands)
    commands.add_parser(
        "check", help="Validate references, dimensions, task dependencies and access"
    )
    report = commands.add_parser(
        "report", help="Generate summary, BOM CSV, worksheet, SVG and JSON"
    )
    report.add_argument("--out", type=Path, default=Path("build/garage-wall"))
    package = commands.add_parser("package-cuts", help="Package cut DXFs/SVGs, lists, BOM and source")
    package.add_argument("--out", type=Path, default=Path("build/garage-wall/cut-package.zip"))
    measure = commands.add_parser("measure", help="Record a measured or proposed dimension")
    measure.add_argument("key", choices=MEASUREMENTS)
    measure.add_argument("value", type=float)
    measure.add_argument("--unit", choices=("in", "mm"), default="in")
    measure.add_argument("--status", choices=("measured", "proposed"), default="measured")
    measure.add_argument("--source", required=True)
    task = commands.add_parser("task", help="Change progress, with evidence and dependency checks")
    task.add_argument("id")
    task.add_argument("status", choices=sorted(STATES))
    task.add_argument("--evidence", required=True)
    issue = commands.add_parser("issue", help="Create, update or resolve an issue")
    issue.add_argument("id")
    issue.add_argument("--title")
    issue.add_argument("--status", choices=("open", "resolved"), default="open")
    issue.add_argument("--blocks", nargs="*", help="Task IDs; omission preserves current links")
    issue.add_argument("--evidence", required=True)
    bom = commands.add_parser(
        "bom", help="Record required quantity, current stock and outstanding orders"
    )
    bom.add_argument("id")
    for key in ("required", "on-hand", "ordered", "consumed"):
        bom.add_argument(f"--{key}", type=float)
    bom.add_argument("--specification")
    bom.add_argument("--source", required=True)
    link = commands.add_parser("link-model", help="Register an associated file/model/reference")
    link.add_argument("id")
    link.add_argument("uri")
    link.add_argument("--title", required=True)
    link.add_argument(
        "--status", choices=("unmeasured", "proposed", "measured", "reference"), default="reference"
    )
    link.add_argument("--source", required=True)
    envelope = commands.add_parser(
        "envelope", help="Record a measured swept clearance bounding box"
    )
    envelope.add_argument("purpose", choices=("operation", "service", "panel_removal"))
    envelope.add_argument(
        "box", nargs=6, type=float, metavar="N", help="x y z width height depth, inches"
    )
    envelope.add_argument("--source", required=True)
    obstacle = commands.add_parser("obstacle", help="Register a measured obstruction bounding box")
    obstacle.add_argument("id")
    obstacle.add_argument(
        "box", nargs=6, type=float, metavar="N", help="x y z width height depth, inches"
    )
    obstacle.add_argument("--source", required=True)
    survey = commands.add_parser("survey", help="Record obstacle survey completeness")
    survey.add_argument("status", choices=("unknown", "complete"))
    survey.add_argument("--evidence", required=True)
    export = commands.add_parser(
        "export-ifc", help="Export measured/proposed patch geometry using IfcOpenShell"
    )
    export.add_argument("--out", type=Path, default=Path("build/garage-wall/repair.ifc"))
    morning = commands.add_parser("morning", help="Propose work within a two-hour morning budget")
    morning.add_argument("--date", help="Local YYYY-MM-DD; omission leaves the morning undated")
    plan = commands.add_parser("plan", help="Create or revise a bounded provisional work plan")
    plan.add_argument("id")
    for key in ("title", "scope", "deliverable"):
        plan.add_argument(f"--{key}")
    plan.add_argument("--tasks", nargs="+")
    plan.add_argument("--depends-on", nargs="*")
    plan.add_argument("--resolves-issues", nargs="*")
    plan.add_argument(
        "--estimate", type=float, help="Initial minutes; defaults to the one-hour target"
    )
    plan.add_argument(
        "--remaining", type=float, help="Revised remaining minutes; preserves initial estimate"
    )
    dates = plan.add_mutually_exclusive_group()
    dates.add_argument("--date", help="Optional provisional morning, YYYY-MM-DD")
    dates.add_argument("--undated", action="store_true", help="Return to the undated backlog")
    plan.add_argument("--status", choices=("proposed", "in_progress", "deferred"))
    plan.add_argument("--source", required=True)
    log = commands.add_parser(
        "log-time", help="Record actual minutes and partial/completed plan progress"
    )
    log.add_argument("id", help="Work plan ID")
    log.add_argument("minutes", type=float)
    log.add_argument("--date", required=True, help="Local date of work, YYYY-MM-DD")
    log.add_argument("--outcome", choices=("partial", "done"), default="partial")
    log.add_argument(
        "--remaining", type=float, help="Optional revised estimate for unfinished work"
    )
    log.add_argument("--evidence", required=True)
    return p


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    try:
        old = load(args.project)
        project = copy.deepcopy(old)
        if args.command in {"review-package", "propose-review-change", "apply-review-change", "review-demo"}:
            from .review_cli import run

            return run(args, project)
        if args.command == "check":
            g = geometry(project)
            access = access_check(project)
            print(
                json.dumps(
                    {"revision": project["revision"], "geometry": g, "access": access}, indent=2
                )
            )
            return 1 if g["status"] == "invalid" or access["status"] == "conflict" else 0
        if args.command == "report":
            write_report(project, args.out, args.project)
            print(f"Project report: {args.out / 'summary.md'}")
            return 0
        if args.command == "package-cuts":
            from .cut_package import write_package

            if args.out.suffix != ".zip":
                raise ValueError("Cut package output must end in .zip")
            if args.project.resolve() in {args.out.resolve(), args.out.with_suffix('.json').resolve()}:
                raise ValueError("Cut package must not overwrite the project record")
            metadata = write_package(project, args.out)
            print(f"Cut package: {args.out} ({len(metadata['drawings'])} drawings)")
            return 0
        if args.command == "morning":
            print(morning_markdown(project, args.date))
            return 0
        if args.command == "export-ifc":
            from .ifc import export_ifc

            if args.out.resolve() == args.project.resolve():
                raise ValueError("IFC output must not overwrite the project record")
            export_ifc(project, args.out)
            print(f"IFC model: {args.out}")
            return 0
        evidence = getattr(args, "source", None) or getattr(args, "evidence", "")
        if not evidence.strip():
            raise ValueError("Source/evidence cannot be blank")
        if args.command == "measure":
            project["measurements"][args.key] = {
                "value": args.value / 25.4 if args.unit == "mm" else args.value,
                "status": args.status,
                "source": args.source,
            }
            layout_model = next((m for m in project["models"] if m["id"] == "layout"), None)
            if layout_model is not None:
                state = geometry(project)["status"]
                layout_model["status"] = (
                    state if state in {"proposed", "measured"} else "unmeasured"
                )
        elif args.command == "task":
            task = record(project["tasks"], args.id)
            blockers = task_blockers(project, task)
            if args.status in {"in_progress", "done"} and blockers:
                raise ValueError("Resolve prerequisites first: " + ", ".join(blockers))
            task.update(status=args.status, evidence=args.evidence)
        elif args.command == "issue":
            existing = next((i for i in project["issues"] if i["id"] == args.id), None)
            if existing is None:
                if not args.title:
                    raise ValueError("New issues need --title")
                existing = {"id": args.id, "title": args.title, "blocks": [], "resolution": ""}
                project["issues"].append(existing)
            if args.title:
                existing["title"] = args.title
            if args.blocks is not None:
                existing["blocks"] = args.blocks
            existing.update(status=args.status, evidence=args.evidence)
            existing["resolution"] = args.evidence if args.status == "resolved" else ""
        elif args.command == "bom":
            line = record(project["bom"], args.id)
            if args.required is not None and line["basis"] != "manual":
                raise ValueError("Area takeoff is derived; edit measurements instead")
            for field in ("required", "on_hand", "ordered", "consumed", "specification"):
                value = getattr(args, field)
                if value is not None:
                    line[field] = value
            line["source"] = args.source
        elif args.command == "link-model":
            model = {
                "id": args.id,
                "uri": args.uri,
                "title": args.title,
                "status": args.status,
                "source": args.source,
            }
            existing = next((m for m in project["models"] if m["id"] == args.id), None)
            if existing is None:
                project["models"].append(model)
            else:
                existing.update(model)
        elif args.command in {"envelope", "obstacle"}:
            box = dict(zip(("x", "y", "z", "width", "height", "depth"), args.box))
            entry = {"box": box, "source": args.source}
            if args.command == "envelope":
                project["access"]["envelopes"][args.purpose] = entry
            else:
                entry["id"] = args.id
                obstacles = project["access"]["obstacles"]
                existing = next((o for o in obstacles if o["id"] == args.id), None)
                if existing is None:
                    obstacles.append(entry)
                else:
                    existing.update(entry)
        elif args.command == "survey":
            project["access"].update(survey_status=args.status, survey_evidence=args.evidence)
        elif args.command == "plan":
            s = project.setdefault("schedule", copy.deepcopy(scheduling(project)))
            existing = next((plan for plan in s["plans"] if plan["id"] == args.id), None)
            if existing is None:
                estimate = (
                    args.estimate
                    if args.estimate is not None
                    else s["policy"]["plan_target_minutes"]
                )
                existing = {
                    "id": args.id,
                    "title": "",
                    "scope": "",
                    "deliverable": "",
                    "task_ids": [],
                    "depends_on": [],
                    "resolves_issue_ids": [],
                    "estimate_minutes": estimate,
                    "remaining_minutes": estimate,
                    "planned_date": None,
                    "status": "proposed",
                    "source": args.source,
                }
                s["plans"].append(existing)
            elif args.estimate is not None and args.estimate != existing["estimate_minutes"]:
                raise ValueError(
                    "Keep the initial estimate; use --remaining to revise unfinished work"
                )
            for arg, field in (
                ("title", "title"),
                ("scope", "scope"),
                ("deliverable", "deliverable"),
                ("tasks", "task_ids"),
                ("depends_on", "depends_on"),
                ("resolves_issues", "resolves_issue_ids"),
                ("remaining", "remaining_minutes"),
                ("status", "status"),
            ):
                if getattr(args, arg) is not None:
                    existing[field] = getattr(args, arg)
            if args.date is not None or args.undated:
                existing["planned_date"] = args.date
            existing["source"] = args.source
        elif args.command == "log-time":
            s = project.get("schedule", {})
            plan = record(s.get("plans", []), args.id)
            if plan["status"] == "done":
                raise ValueError(
                    "Plan is already complete; create a follow-up plan for further work"
                )
            if args.outcome == "done" and args.remaining not in (None, 0):
                raise ValueError("Completed work has zero remaining minutes")
            remaining = (
                0
                if args.outcome == "done"
                else (args.remaining if args.remaining is not None else plan["remaining_minutes"])
            )
            s["time_log"].append(
                {
                    "id": uuid.uuid4().hex,
                    "plan_id": args.id,
                    "date": args.date,
                    "minutes": args.minutes,
                    "outcome": args.outcome,
                    "evidence": args.evidence,
                    "estimate_minutes": plan["estimate_minutes"],
                    "remaining_before_minutes": plan["remaining_minutes"],
                    "remaining_after_minutes": remaining,
                }
            )
            plan.update(
                status="done" if args.outcome == "done" else "in_progress",
                remaining_minutes=remaining,
            )
        saved = save_revision(args.project, old, project, args.command, evidence)
        print(f"Saved project revision {saved['revision']}; previous record retained in .history/")
        return 0
    except (ValueError, KeyError, TypeError, OSError, ImportError) as error:
        p.exit(2, f"workbench: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
