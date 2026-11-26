"""Project validation, revisions, takeoff and conservative spatial checks.

All geometry uses inches: x right, y up, z out into the garage, origin at
the bottom-left of the proposed rectangular cutback on the finished wall face.
"""

import copy
import hashlib
import json
import math
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

MEASUREMENTS = {
    "patch_width": "Rectangular cutback width; do not use the ragged hole's maximum width",
    "patch_height": "Rectangular cutback height",
    "drywall_thickness": "Existing drywall thickness; record each layer separately in notes",
    "opening_x": "Access rough opening left edge from cutback left datum",
    "opening_y": "Access rough opening bottom edge from cutback bottom datum",
    "opening_width": "Access rough opening clear width",
    "opening_height": "Access rough opening clear height",
    "cover_overlap": "Proposed cover overlap on EACH edge; verify backing and removal",
}
NONNEGATIVE = {"opening_x", "opening_y", "cover_overlap"}
BOX_FIELDS = ("x", "y", "z", "width", "height", "depth")
STATES = {"todo", "in_progress", "blocked", "done"}


def number(value, label, minimum=0, positive=False):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < minimum
        or (positive and value == 0)
    ):
        raise ValueError(
            f"{label}: expected a finite {'positive' if positive else 'nonnegative'} number"
        )


def unique(rows, name):
    ids = [row["id"] for row in rows]
    if any(not isinstance(i, str) or not i.strip() for i in ids) or len(ids) != len(set(ids)):
        raise ValueError(f"{name}: IDs must be nonempty and unique")
    return set(ids)


def validate_box(box, label):
    for key in BOX_FIELDS:
        if key not in box:
            raise ValueError(f"{label}: missing {key}")
        if key in {"x", "y", "z"}:
            number(box[key], f"{label}.{key}", minimum=-math.inf)
        else:
            number(box[key], f"{label}.{key}", positive=True)


def validate(p):
    from .inventory import validate_inventory

    validate_inventory(p)
    if p["schema_version"] != 1 or p["units"] != "in":
        raise ValueError("Expected schema_version 1 and inch geometry")
    if not p["id"] or not p["title"]:
        raise ValueError("Project identity and title are required")
    number(p["revision"], "revision")
    if not isinstance(p["revision"], int):
        raise ValueError("revision must be an integer")
    if set(p["measurements"]) != set(MEASUREMENTS):
        raise ValueError("Measurement keys do not match this model contract")
    unique(p.get("observations", []), "field observations")
    for observation in p.get("observations", []):
        number(observation["value"], observation["id"], positive=True)
        if observation["unit"] != "in" or observation["status"] not in {"measured", "proposed"}:
            raise ValueError(
                "Field length observations need inch units and measured/proposed status"
            )
        if not isinstance(observation["approximate"], bool):
            raise ValueError("Field observations must state whether they are approximate")
        if not observation["source"].strip() or not observation["subject"].strip():
            raise ValueError("Field observations need a subject and source")
    unique(p.get("site_conditions", []), "site conditions")
    for condition in p.get("site_conditions", []):
        if any(not condition[key].strip() for key in ("subject", "value", "source")):
            raise ValueError("Site conditions need a subject, description and source")
    for key, m in p["measurements"].items():
        if m["status"] not in {"unknown", "proposed", "measured"}:
            raise ValueError(f"{key}: invalid measurement status")
        if m["status"] == "unknown":
            if m["value"] is not None:
                raise ValueError(f"{key}: unknown values must be null")
        else:
            number(m["value"], key, positive=key not in NONNEGATIVE)
            if not m["source"].strip():
                raise ValueError(f"{key}: source is required")
    tasks = unique(p["tasks"], "tasks")
    issues = unique(p["issues"], "issues")
    models = unique(p["models"], "models")
    unique(p["bom"], "bom")
    for task in p["tasks"]:
        if task["status"] not in STATES:
            raise ValueError(f"{task['id']}: invalid task status")
        if not set(task["depends_on"]) <= tasks or task["id"] in task["depends_on"]:
            raise ValueError(f"{task['id']}: invalid dependency")
        if not set(task["issue_ids"]) <= issues or not set(task["model_ids"]) <= models:
            raise ValueError(f"{task['id']}: broken project reference")
        if task["status"] == "done" and not task["evidence"].strip():
            raise ValueError(f"{task['id']}: completion needs evidence")
    by_id = {t["id"]: t for t in p["tasks"]}

    def visit(key, trail):
        if key in trail:
            raise ValueError("Task dependency cycle")
        for dependency in by_id[key]["depends_on"]:
            visit(dependency, trail | {key})
            if by_id[key]["status"] == "done" and by_id[dependency]["status"] != "done":
                raise ValueError(f"{key}: finish dependency {dependency} first")

    for key in tasks:
        visit(key, set())
    for issue in p["issues"]:
        if issue["status"] not in {"open", "resolved"}:
            raise ValueError(f"{issue['id']}: invalid issue status")
        if not set(issue["blocks"]) <= tasks:
            raise ValueError(f"{issue['id']}: unknown blocked task")
        if issue["status"] == "resolved" and not issue["resolution"].strip():
            raise ValueError(f"{issue['id']}: resolution evidence required")
        if issue["status"] == "open" and any(by_id[t]["status"] == "done" for t in issue["blocks"]):
            raise ValueError(f"{issue['id']}: open issue blocks a completed task")
    for line in p["bom"]:
        if line["basis"] not in {"manual", "fixed_area", "cover_area", "side_infill_area"}:
            raise ValueError(f"{line['id']}: invalid quantity basis")
        if line["basis"] != "manual" and (line["unit"] != "ft2" or line["required"] is not None):
            raise ValueError("Derived area lines must use ft2 and null required")
        for field in ("required", "on_hand", "ordered", "consumed"):
            if line[field] is not None:
                number(line[field], f"{line['id']}.{field}")
        if not set(line["task_ids"]) <= tasks or not set(line["model_ids"]) <= models:
            raise ValueError(f"{line['id']}: broken BOM reference")
        if line["phase"] not in {"now", "later"}:
            raise ValueError("Invalid BOM phase")
        if (
            line["basis"] == "manual"
            and line["required"] is not None
            and not line["source"].strip()
        ):
            raise ValueError("Manual quantities need a source")
    for item in p["models"]:
        if item["status"] not in {"unmeasured", "proposed", "measured", "reference"}:
            raise ValueError("Invalid associated model status")
        if not item["uri"].strip() or not item["source"].strip():
            raise ValueError("Associated models need a URI and provenance")
    strategy = p.get("repair_strategy")
    if strategy is not None:
        if (
            strategy.get("layout") not in {"top_bottom_deferred_sides", "two_l_panels", "single_panel"}
            or (strategy.get("layout") == "top_bottom_deferred_sides" and
                strategy.get("cover_supports")
                != {"left": "shared_left_backer", "right": "existing_right_stud"})
            or not strategy.get("source", "").strip()
        ):
            raise ValueError("Repair strategy needs a supported layout, cover supports and source")
        if "cover_right_edge" in strategy and (
                strategy["layout"] != "top_bottom_deferred_sides"
                or strategy["cover_right_edge"] != "repair_boundary"):
            raise ValueError("A cover ending at the repair boundary needs the staged layout")
        if "defer_side_infill_dimensions" in strategy and (
                strategy["layout"] != "top_bottom_deferred_sides"
                or not isinstance(strategy["defer_side_infill_dimensions"], bool)):
            raise ValueError("Deferred infill dimensions need a boolean on the staged layout")
        landing = strategy.get("right_stud_landing")
        if landing is not None:
            number(landing["value"], "right_stud_landing")
            if landing["status"] not in {"proposed", "measured"} or not landing["source"].strip():
                raise ValueError("Right stud landing needs measured/proposed status and a source")
            width = p["measurements"]["patch_width"]["value"]
            if width is not None and landing["value"] >= width:
                raise ValueError("Right stud landing must leave clear repair width")
        backing = strategy.get("backing_design")
        if backing is not None:
            if backing["status"] != "proposed" or not backing["source"].strip():
                raise ValueError("Backing study needs proposed status and provenance")
            for key in ("pipe_top_gap", "pipe_radius", "elbow_radius", "left_run_extension",
                        "left_pipe_gap", "backer_width", "backer_thickness",
                        "header_pipe_gap", "header_height"):
                number(backing[key], key, positive=True)
            number(backing["pipe_center_z"], "pipe_center_z", minimum=-math.inf)
            if backing["elbow_radius"] <= backing["pipe_radius"]:
                raise ValueError("Elbow bend radius must exceed tube radius")
            stacked = backing.get("layout") == "stacked_field_fit"
            if backing.get("layout", "pipe_separated") not in {"pipe_separated", "stacked_field_fit"}:
                raise ValueError("Unsupported backing layout")
            if stacked:
                for key in ("left_length", "header_length", "header_panel_overlap"):
                    number(backing[key], key, positive=True)
                if backing["header_panel_overlap"] >= backing["header_height"]:
                    raise ValueError("Stacked header must extend behind existing drywall")
                if backing.get("cut_status", "proposed") not in {"proposed", "measured"}:
                    raise ValueError("Backing cut status must be measured or proposed")
            elif backing["header_pipe_gap"] >= backing["pipe_top_gap"]:
                raise ValueError("Header must overlap the panel top to support its fastening")
            if not stacked and backing["header_height"] <= backing["pipe_top_gap"]-backing["header_pipe_gap"]:
                raise ValueError("Header study must extend behind existing drywall above the panel")
            height = p["measurements"]["patch_height"]["value"]
            if stacked and (height is None or height < backing["left_length"]+backing["header_panel_overlap"]):
                raise ValueError("Stacked backer needs a valid bottom datum within the repair envelope")
            if not stacked and (height is None or height <= (backing["pipe_top_gap"] + 2*backing["pipe_radius"]
                                           + backing["left_pipe_gap"])):
                raise ValueError("Shortened left backing must have positive length below the pipe")
        cutting = strategy.get("access_cutting")
        if cutting is not None:
            if (strategy["layout"] != "single_panel" or cutting["status"] != "proposed"
                    or not cutting["source"].strip() or cutting["sequence"] != "after_attachment"):
                raise ValueError("Access cutting needs a sourced single-panel plan after attachment")
            allowance = cutting["finish_allowance_per_edge"]
            number(allowance, "finish_allowance_per_edge", positive=True)
            for key in ("opening_width", "opening_height"):
                size = p["measurements"][key]["value"]
                if size is not None and 2*allowance >= size:
                    raise ValueError("Rasp allowance must leave a positive undersize cut guide")
        if strategy["layout"] == "single_panel" and cutting is None:
            raise ValueError("Single panel needs an explicit access-cutting sequence")
        stiffeners = strategy.get("panel_stiffeners")
        if stiffeners is not None:
            if (strategy["layout"] not in {"two_l_panels", "single_panel"} or stiffeners["status"] != "proposed"
                    or not stiffeners["source"].strip() or not stiffeners["attachment"].strip()):
                raise ValueError("Panel stiffeners need a sourced, proposed panel design and attachment state")
            for key in ("setback", "strip_width", "thickness", "perimeter_gap"):
                number(stiffeners[key], key, positive=True)
            from .panels import panel_stiffeners

            study = panel_stiffeners(p)
            if study["status"] == "invalid":
                raise ValueError(study["reason"])
    access = p["access"]
    if set(access["envelopes"]) != {"operation", "service", "panel_removal"}:
        raise ValueError("Expected operation, service and panel_removal envelopes")
    for key, envelope in access["envelopes"].items():
        if envelope["box"] is not None:
            validate_box(envelope["box"], key)
            if not envelope["source"].strip():
                raise ValueError("Envelope source is required")
    unique(access["obstacles"], "obstacles")
    for obstacle in access["obstacles"]:
        validate_box(obstacle["box"], obstacle["id"])
        if not obstacle["source"].strip():
            raise ValueError("Obstacle source is required")
    if access["survey_status"] not in {"unknown", "complete"}:
        raise ValueError("Invalid obstacle survey status")
    if access["survey_status"] == "complete" and not access["survey_evidence"].strip():
        raise ValueError("A complete survey needs evidence")
    from .cuts import validate_mockup
    from .handle import validate_motion
    from .schedule import validate_schedule

    validate_motion(p)
    validate_mockup(p)
    validate_schedule(p)
    return p


def load(path):
    return validate(json.loads(Path(path).read_text()))


def digest(p):
    return hashlib.sha256(json.dumps(p, sort_keys=True, allow_nan=False).encode()).hexdigest()


def atomic_write(path, contents):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".workbench-")
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(contents)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def save_revision(path, old, new, action, evidence):
    """Validate first; keep the previous full record before replacing the file.

    Hash check catches stale sequential edits; this is a single-writer local tool,
    not a concurrent store or a tamper-proof audit ledger.
    """
    if digest(load(path)) != digest(old):
        raise ValueError("Project changed since loading; reload before saving")
    new = copy.deepcopy(new)
    new["revision"] = old["revision"] + 1
    new["history"].append(
        {
            "revision": new["revision"],
            "at": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "evidence": evidence,
            "previous_sha256": digest(old),
        }
    )
    validate(new)
    history = Path(path).parent / ".history" / f"{old['revision']:04}-{digest(old)}.json"
    atomic_write(history, json.dumps(old, indent=2, allow_nan=False) + "\n")
    atomic_write(path, json.dumps(new, indent=2, allow_nan=False) + "\n")
    return new


def repair_envelope(p):
    """Gross planning geometry, independent of an unfinished access layout.

    Areas are per modeled layer. Edge runs describe the rectangle, not stock
    lengths or required backing. They never become net BOM/purchase quantities.
    """
    keys = ("patch_width", "patch_height")
    missing = [key for key in keys if p["measurements"][key]["value"] is None]
    if missing:
        return {"status": "unknown", "missing": missing}
    width, height = (p["measurements"][key]["value"] for key in keys)
    return {
        "status": "measured"
        if all(p["measurements"][key]["status"] == "measured" for key in keys)
        else "proposed",
        "missing": [],
        "width": width,
        "height": height,
        "drywall_thickness": p["measurements"]["drywall_thickness"]["value"],
        "gross_area_ft2_per_layer": width * height / 144,
        "perimeter_in": 2 * (width + height),
        "edge_lengths_in": {"top": width, "bottom": width, "left": height, "right": height},
    }


def geometry(p):
    if p.get("repair_strategy", {}).get("layout") in {"two_l_panels", "single_panel"}:
        return l_geometry(p)
    m = {key: item["value"] for key, item in p["measurements"].items()}
    staged = p.get("repair_strategy", {}).get("layout") == "top_bottom_deferred_sides"
    deferred = staged and p["repair_strategy"].get("defer_side_infill_dimensions", False)
    required = (
        {"patch_width", "patch_height", "opening_y", "opening_height"}
        if staged else set(MEASUREMENTS) - {"drywall_thickness", "cover_overlap"}
    )
    missing = sorted(key for key in required if m[key] is None)
    if missing:
        return {"status": "unknown", "missing": missing, "errors": []}
    w, h = m["patch_width"], m["patch_height"]
    landing = p.get("repair_strategy", {}).get("right_stud_landing", {})
    clear_width = w - landing.get("value", 0) if staged else w
    x, y, ow, oh = (m[k] for k in ("opening_x", "opening_y", "opening_width", "opening_height"))
    errors = []
    future_known = not deferred and x is not None and ow is not None
    if (future_known and x + ow > clear_width) or y + oh > h:
        errors.append("Access rough opening extends outside the rectangular cutback")
    overlap = m["cover_overlap"]
    if not staged and overlap is not None and (
        x < overlap or y < overlap or x + ow + overlap > w or y + oh + overlap > h
    ):
        errors.append(
            "Cover extends beyond modeled cutback; model adjacent wall/supports before using this layout"
        )
    if errors:
        return {"status": "invalid", "missing": [], "errors": errors}
    future_opening = {"x": x, "y": y, "width": ow, "height": oh} if future_known else None
    opening = future_opening
    later_pieces = []
    if staged:
        # Boards include the stud landing; the clear opening stops at the stud side.
        pieces = [
            {"id": "repair-bottom", "x": 0, "y": 0, "width": w, "height": y},
            {"id": "repair-top", "x": 0, "y": y + oh, "width": w, "height": h - y - oh},
        ]
        if any(r["height"] <= 0 for r in pieces):
            return {"status": "invalid", "missing": [], "errors": [
                "Initial two-board layout needs material above and below the opening"
            ]}
        later_pieces = [] if not future_known else [
            {"id": "infill-left", "x": 0, "y": y, "width": x, "height": oh},
            {"id": "infill-right", "x": x + ow, "y": y, "width": w - x - ow, "height": oh},
        ]
        later_pieces = [r for r in later_pieces if r["width"] > 0]
        opening = {"x": 0, "y": y, "width": clear_width, "height": oh}
    else:
        # Legacy complete repair, partitioned into non-overlapping rectangles.
        pieces = [
            {"id": "fixed-left", "x": 0, "y": 0, "width": x, "height": h},
            {"id": "fixed-right", "x": x + ow, "y": 0, "width": w - x - ow, "height": h},
            {"id": "fixed-bottom", "x": x, "y": 0, "width": ow, "height": y},
            {"id": "fixed-top", "x": x, "y": y + oh, "width": ow, "height": h - y - oh},
        ]
        pieces = [r for r in pieces if r["width"] > 0 and r["height"] > 0]
    cover = (
        None
        if overlap is None
        else {
            "id": "temporary-cover",
            "x": opening["x"] - overlap,
            "y": y - overlap,
            "width": opening["width"] + 2 * overlap,
            "height": oh + 2 * overlap,
        }
    )
    if cover is not None and staged and p["repair_strategy"].get("cover_right_edge") == "repair_boundary":
        # Cover the stud landing completely and stop against the perpendicular wall.
        cover["width"] = w + overlap
    return {
        "status": "measured"
        if all(
            item["status"] == "measured"
            for item in p["measurements"].values()
            if item["value"] is not None
        ) and landing.get("status", "measured") == "measured"
        else "proposed",
        "missing": [],
        "errors": [],
        "width": w,
        "height": h,
        "opening": opening,
        "future_opening": future_opening,
        "pieces": pieces,
        "later_pieces": later_pieces,
        "support_status": "unverified",
        "cover": cover,
        "fixed_area": sum(r["width"] * r["height"] for r in pieces) / 144,
        "side_infill_area": (
            None if staged and not future_known
            else sum(r["width"] * r["height"] for r in later_pieces) / 144
        ),
        "cover_area": None if cover is None else cover["width"] * cover["height"] / 144,
    }


def l_geometry(p):
    """Installed small-opening geometry, distinct from blanks and cutting sequence."""
    from .panels import l_panels, single_panel

    m = p["measurements"]
    keys = ("patch_width", "patch_height", "opening_width", "opening_height")
    missing = [key for key in keys + ("opening_x", "opening_y") if m[key]["value"] is None]
    result = dict(status="unknown", missing=missing, errors=[], cover=None, cover_area=None,
                  side_infill_area=0, later_pieces=[], support_status="unverified")
    if any(m[key]["value"] is None for key in keys):
        return result
    W, H, w, h = (m[key]["value"] for key in keys)
    if w >= W or h >= H:
        return {**result, "status": "invalid", "errors": ["Opening leaves no surrounding panel material"]}
    result.update(width=W, height=H, fixed_area=(W * H - w * h) / 144,
                  area_status="measured" if all(m[k]["status"] == "measured" for k in keys) else "proposed")
    if missing:
        return result
    x, y, overlap = (m[k]["value"] for k in ("opening_x", "opening_y", "cover_overlap"))
    try:
        factory = single_panel if p["repair_strategy"]["layout"] == "single_panel" else l_panels
        pieces = factory(W, H, x, y, w, h)
        landing = p.get("repair_strategy", {}).get("right_stud_landing", {}).get("value", 0)
        if x + w > W - landing:
            raise ValueError("Access opening extends into the modeled right stud landing")
    except ValueError as error:
        return {**result, "status": "invalid", "errors": [str(error)], "fixed_area": None}
    if overlap is not None and (x < overlap or y < overlap or
                                x + w + overlap > W or y + h + overlap > H):
        return {**result, "status": "invalid", "fixed_area": None,
                "errors": ["Cover extends beyond modeled cutback"]}
    cover = None if overlap is None else dict(id="temporary-cover", x=x-overlap, y=y-overlap,
                                              width=w+2*overlap, height=h+2*overlap)
    return {**result, "status": "proposed", "pieces": pieces,
            "opening": dict(x=x, y=y, width=w, height=h), "future_opening": None,
            "cover": cover, "cover_area": None if cover is None else cover["width"] * cover["height"] / 144}


def overlaps(a, b):
    # Touching a clearance envelope counts as an interference (zero spare margin).
    return all(
        a[k] <= b[k] + b[size] and b[k] <= a[k] + a[size]
        for k, size in zip(("x", "y", "z"), ("width", "height", "depth"))
    )


def access_check(p):
    g = geometry(p)
    access = p["access"]
    checks = []
    for purpose, envelope in access["envelopes"].items():
        reasons, unknowns = [], []
        box = envelope["box"]
        if box is None:
            unknowns.append("Measured clearance-inclusive envelope is missing")
        if g["status"] in {"invalid", "unknown"}:
            unknowns.append("Valid rough opening layout is missing")
            reasons.extend(g["errors"])
        elif g["status"] == "proposed":
            unknowns.append("Opening layout still includes proposed dimensions")
        if access["survey_status"] != "complete":
            unknowns.append("Obstacle survey is incomplete")
        if box is not None:
            if purpose != "panel_removal" and "opening" in g:
                o = g["opening"]
                if any(
                    box[k] < o[k] or box[k] + box[size] > o[k] + o[size]
                    for k, size in (("x", "width"), ("y", "height"))
                ):
                    reasons.append("Envelope projection does not fit through the rough opening")
            for obstacle in access["obstacles"]:
                if overlaps(box, obstacle["box"]):
                    reasons.append(f"Envelope touches/intersects obstacle {obstacle['id']}")
        status = "conflict" if reasons else "unknown" if unknowns else "preliminary_fit"
        checks.append(
            {"purpose": purpose, "status": status, "reasons": reasons, "unknowns": unknowns}
        )
    status = (
        "conflict"
        if any(c["status"] == "conflict" for c in checks)
        else (
            "preliminary_fit"
            if all(c["status"] == "preliminary_fit" for c in checks)
            else "unknown"
        )
    )
    return {
        "status": status,
        "checks": checks,
        "meaning": (
            "Bounding-box screening only. Record handle travel, hand/tool reach, service and panel removal "
            "as clearance-inclusive swept envelopes. A fit still needs a physical trial; conflicts require "
            "a revised opening, assembly or plumbing arrangement."
        ),
    }


def takeoff(p):
    from .inventory import inventory_review

    g = geometry(p)
    result = []
    for item in p["bom"]:
        row = copy.deepcopy(item)
        row["inventory_review"] = inventory_review(p, row)
        required = row["required"] if row["basis"] == "manual" else g.get(row["basis"])
        row["required"] = required
        row["quantity_status"] = (
            "unknown"
            if required is None
            else (g.get("area_status", g["status"]) if row["basis"] != "manual" else "recorded")
        )
        if row["basis"] != "manual":
            row["source"] = (
                f"{row['basis']} derived from project SHA-256 {digest(p)}; see measurement provenance"
            )
        remaining = (
            None
            if required is None or row["consumed"] is None
            else max(0, required - row["consumed"])
        )
        row["remaining"] = remaining
        row["to_buy"] = (
            None
            if remaining is None or row["on_hand"] is None or row["ordered"] is None
            else max(0, remaining - row["on_hand"] - row["ordered"])
        )
        row["specification_status"] = (
            "unresolved" if not row["specification"].strip() else "recorded"
        )
        result.append(row)
    return result


def task_blockers(p, task):
    tasks = {t["id"]: t for t in p["tasks"]}
    return [f"Task {key}" for key in task["depends_on"] if tasks[key]["status"] != "done"] + [
        f"Issue {i['id']}"
        for i in p["issues"]
        if i["status"] == "open" and task["id"] in i["blocks"]
    ]
