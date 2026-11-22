"""Provisional morning work plans, independent of task completion and actual time."""

from datetime import date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .model import number, unique

DEFAULT_POLICY = {
    "plan_target_minutes": 60,
    "morning_target_minutes": 120,
    "timezone": "America/New_York",
    "cadence": "morning_when_available",
    "urgency": "non_emergency",
    "estimate_status": "provisional",
}


def scheduling(p):
    # Older project records remain usable without inventing a scheduled commitment.
    return p.get("schedule", {"policy": DEFAULT_POLICY, "plans": [], "time_log": []})


def day_value(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Use a calendar date in YYYY-MM-DD format")
    return value


def validate_schedule(p):
    s = scheduling(p)
    policy = s["policy"]
    for field in ("plan_target_minutes", "morning_target_minutes"):
        number(policy[field], field, positive=True)
    if policy["plan_target_minutes"] > policy["morning_target_minutes"]:
        raise ValueError("Plan target must fit within the morning target")
    try:
        ZoneInfo(policy["timezone"])
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Unknown schedule timezone") from None
    if policy["estimate_status"] != "provisional":
        raise ValueError("Estimates are currently provisional")
    plans = unique(s["plans"], "work plans")
    tasks = {t["id"] for t in p["tasks"]}
    issues = {i["id"]: i for i in p["issues"]}
    by_id = {plan["id"]: plan for plan in s["plans"]}
    for plan in s["plans"]:
        if (
            not plan["title"].strip()
            or not plan["scope"].strip()
            or not plan["deliverable"].strip()
        ):
            raise ValueError("Plans need a title, bounded scope and deliverable")
        if not plan["source"].strip():
            raise ValueError("Plans need a source")
        if not plan["task_ids"] or not set(plan["task_ids"]) <= tasks:
            raise ValueError("Work plan has missing or invalid task links")
        if not set(plan["depends_on"]) <= plans or plan["id"] in plan["depends_on"]:
            raise ValueError("Invalid work plan dependency")
        for key in plan["resolves_issue_ids"]:
            if key not in issues or not set(issues[key]["blocks"]) & set(plan["task_ids"]):
                raise ValueError("A resolution plan must link to an issue blocking its tasks")
        number(plan["estimate_minutes"], "estimate_minutes", positive=True)
        number(plan["remaining_minutes"], "remaining_minutes")
        if plan["status"] not in {"proposed", "in_progress", "done", "deferred"}:
            raise ValueError("Invalid work plan status")
        if (plan["remaining_minutes"] == 0) != (plan["status"] == "done"):
            raise ValueError("Only completed work plans have zero remaining minutes")
        if plan["planned_date"] is not None:
            day_value(plan["planned_date"])
    visited = set()

    def visit(key, trail):
        if key in trail:
            raise ValueError("Work plan dependency cycle")
        if key in visited:
            return
        for dep in by_id[key]["depends_on"]:
            visit(dep, trail | {key})
            if by_id[key]["status"] == "done" and by_id[dep]["status"] != "done":
                raise ValueError(
                    "Finish prerequisite work plans before completing a dependent plan"
                )
        visited.add(key)

    for key in plans:
        visit(key, set())
    unique(s["time_log"], "time log")
    for entry in s["time_log"]:
        if entry["plan_id"] not in plans or not entry["evidence"].strip():
            raise ValueError("Time entry needs a valid plan and evidence")
        day_value(entry["date"])
        number(entry["minutes"], "actual minutes", positive=True)
        number(entry["estimate_minutes"], "estimate at time of logging", positive=True)
        number(entry["remaining_before_minutes"], "remaining before logging", positive=True)
        number(entry["remaining_after_minutes"], "remaining after logging")
        if entry["outcome"] not in {"partial", "done"}:
            raise ValueError("Invalid time log outcome")
    unique(s.get("unplanned_time_log", []), "unplanned time log")
    for entry in s.get("unplanned_time_log", []):
        if entry["task_id"] not in tasks or not entry["evidence"].strip():
            raise ValueError("Unplanned work needs a task and evidence")
        if entry["date"] is not None:
            day_value(entry["date"])
        day_value(entry["reported_date"])
        number(entry["minutes"], "unplanned actual minutes", positive=True)


def morning(p, day=None):
    """Pack a tentative queue without changing dates, estimates or progress.

    A prerequisite plan can be selected earlier in this same proposal, but its
    successor is explicitly conditional. Completing a plan never completes a task.
    """
    if day is not None:
        day_value(day)
    s = scheduling(p)
    unplanned = s.get("unplanned_time_log", [])
    plans = {plan["id"]: plan for plan in s["plans"]}
    tasks = {t["id"]: t for t in p["tasks"]}
    entries = s["time_log"] + unplanned
    actual = sum(e["minutes"] for e in entries if e["date"] == day) if day else 0
    capacity = max(0, s["policy"]["morning_target_minutes"] - actual)
    selected, waiting = [], []
    selected_ids = set()
    candidates = [plan for plan in s["plans"] if plan["status"] not in {"done", "deferred"}]
    # Explicitly dated work comes first; a carried date is not treated as a deadline.
    candidates.sort(key=lambda plan: (plan["planned_date"] is None, plan["planned_date"] or ""))
    pending = list(candidates)
    while pending:
        progressed = False
        for plan in list(pending):
            if plan["planned_date"] and (day is None or plan["planned_date"] > day):
                continue
            if any(
                plans[d]["status"] != "done" and d not in selected_ids for d in plan["depends_on"]
            ):
                continue
            blockers = [
                f"Task {dep}"
                for key in plan["task_ids"]
                for dep in tasks[key]["depends_on"]
                if tasks[dep]["status"] != "done"
            ] + [
                f"Issue {issue['id']}"
                for issue in p["issues"]
                if issue["status"] == "open"
                and set(issue["blocks"]) & set(plan["task_ids"])
                and issue["id"] not in plan["resolves_issue_ids"]
            ]
            if blockers or plan["remaining_minutes"] > capacity:
                continue
            selected.append(
                {**plan, "conditional_on": [d for d in plan["depends_on"] if d in selected_ids]}
            )
            selected_ids.add(plan["id"])
            capacity -= plan["remaining_minutes"]
            pending.remove(plan)
            progressed = True
            # Reconsider an earlier dependent before filling the budget with later work.
            break
        if not progressed:
            break
    for plan in pending:
        reasons = []
        if plan["planned_date"] and (day is None or plan["planned_date"] > day):
            reasons.append(f"Dated {plan['planned_date']}; request that morning to include it")
        reasons += [
            f"Plan {d}"
            for d in plan["depends_on"]
            if plans[d]["status"] != "done" and d not in selected_ids
        ]
        reasons += [
            f"Task {dep}"
            for key in plan["task_ids"]
            for dep in tasks[key]["depends_on"]
            if tasks[dep]["status"] != "done"
        ]
        reasons += [
            f"Issue {i['id']}"
            for i in p["issues"]
            if i["status"] == "open"
            and set(i["blocks"]) & set(plan["task_ids"])
            and i["id"] not in plan["resolves_issue_ids"]
        ]
        if plan["remaining_minutes"] > capacity:
            reasons.append("Outside remaining morning budget; carry forward or split scope")
        waiting.append({"id": plan["id"], "title": plan["title"], "reasons": reasons})
    return {
        "date": day,
        "policy": s["policy"],
        "actual_minutes_today": actual if day else None,
        "planned_minutes": sum(plan["remaining_minutes"] for plan in selected),
        "unallocated_minutes": capacity,
        "plans": selected,
        "waiting": waiting,
        "actual_minutes_total": sum(e["minutes"] for e in entries),
        "undated_actual_minutes": sum(e["minutes"] for e in unplanned if e["date"] is None),
        "unplanned_task_ids": [
            t["id"]
            for t in p["tasks"]
            if t["status"] != "done" and not any(t["id"] in plan["task_ids"] for plan in candidates)
            and t.get("applicability") != "superseded"
        ],
    }


def morning_markdown(p, day=None):
    m = morning(p, day)

    def text(value):
        return str(value).replace("\n", " ")

    recorded = (
        f"{m['actual_minutes_today']:g} min" if day else "not evaluated for an undated proposal"
    )
    lines = [
        "# Provisional morning work plan",
        "",
        f"Morning: {day or 'next available morning — no date committed'} "
        f"({m['policy']['timezone']}).",
        "",
        f"Target: about {m['policy']['plan_target_minutes']:g} minutes per plan; "
        f"about {m['policy']['morning_target_minutes']:g} minutes per morning when available.",
        "",
        "This is a non-emergency project. These are provisional scopes, not deadlines. "
        "Include setup, recording and cleanup inside each timebox. If a scope does not "
        "fit, stop at a sensible point, record partial progress and carry it forward.",
        "",
        f"Proposed work: {m['planned_minutes']:g} min. "
        f"Recorded on this date: {recorded}. "
        f"Unallocated budget: {m['unallocated_minutes']:g} min.",
        "",
    ]
    for index, plan in enumerate(m["plans"], 1):
        lines += [
            f"## {index}. {text(plan['title'])} — {plan['remaining_minutes']:g} min",
            "",
            f"Plan `{plan['id']}` · original estimate {plan['estimate_minutes']:g} min.",
            "",
            f"Scope: {text(plan['scope'])}",
            "",
            f"Deliverable: {text(plan['deliverable'])}",
            "",
        ]
        if plan["conditional_on"]:
            lines += [
                "Conditional on finishing: "
                + ", ".join(plan["conditional_on"])
                + ". Otherwise carry forward.",
                "",
            ]
        if plan["remaining_minutes"] > m["policy"]["plan_target_minutes"]:
            lines += [
                "This exceeds the plan target; split the scope before starting if practical.",
                "",
            ]
    if not m["plans"]:
        lines += [
            "No eligible plan fits this morning's remaining budget. Review the backlog; no work is auto-completed.",
            "",
        ]
    lines += ["## Other proposed work", ""]
    lines.extend(
        f"- {text(w['title'])} (`{w['id']}`): {'; '.join(w['reasons'])}." for w in m["waiting"]
    )
    if m["unplanned_task_ids"]:
        lines += [
            "",
            "Tasks still needing a future scoped work plan: "
            + ", ".join(m["unplanned_task_ids"])
            + ".",
        ]
    entries = scheduling(p)["time_log"]
    if entries:
        lines += ["", "## Recorded work", ""]
        lines.extend(
            f"- {e['date']}: {e['plan_id']}, {e['minutes']:g} min, {e['outcome']} — {text(e['evidence'])}"
            for e in entries
        )
    unplanned = scheduling(p).get("unplanned_time_log", [])
    if unplanned:
        lines += ["", "## Reported work without a matched plan estimate", ""]
        lines.extend(
            f"- {e['date'] or 'Work date unconfirmed'} (reported {e['reported_date']}): "
            f"{e['task_id']}, {e['minutes']:g} min — {text(e['evidence'])}"
            for e in unplanned
        )
        lines += ["", "These actuals do not establish estimate accuracy. Undated work "
                  "does not consume an assumed morning's budget."]
    lines += [
        "",
        "## Session notes",
        "",
        "Date: ______  Plan: ______  Actual minutes: ______",
        "",
        "Outcome: partial / done  Deliverable or finding: ____________________",
        "",
        "Next step / revised remaining minutes: ____________________________",
        "",
        "Finishing a work plan does not automatically finish its linked project task. "
        "Actual time is kept separately; estimates are not automatically recalibrated.",
        "",
    ]
    return "\n".join(lines)
