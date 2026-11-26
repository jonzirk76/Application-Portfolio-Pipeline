"""Explicit proposals and guarded single-writer edits, with recovery evidence."""

import copy
from pathlib import Path

from .model import (
    MEASUREMENTS,
    atomic_write,
    digest,
    geometry,
    load,
    number,
    save_revision,
    validate,
)
from .review import decode, encoded, review_package, sha, write_review


def propose_change(project, report, occurrence_id, key, value, unit, rationale):
    if not isinstance(report, dict) or report.get("id") != sha(encoded({k: v for k, v in report.items() if k != "id"})):
        raise ValueError("Invalid or modified review report")
    if report["source_sha256"] != digest(project) or report["project_id"] != project["id"]:
        raise ValueError("Review is for a different project revision")
    finding = next((f for f in report["findings"] if f["occurrence_id"] == occurrence_id), None)
    if finding is None or finding["result"] not in {"fail", "unknown"}:
        raise ValueError("Select a failing or unknown review finding")
    if key not in MEASUREMENTS or unit not in {"in", "mm"} or not rationale.strip():
        raise ValueError("Proposal needs an allowed measurement, unit and rationale")
    number(value, "proposed measurement")
    request = {"schema_version": 1, "project_id": project["id"],
               "expected_source_sha256": digest(project), "review_id": report["id"],
               "finding_key": finding["key"], "finding_occurrence_id": occurrence_id,
               "measurement": key, "old": copy.deepcopy(project["measurements"][key]),
               "value": value, "unit": unit, "rationale": rationale,
               "status": "proposed", "measurement_status": "proposed"}
    request["id"] = sha(encoded(request))
    preview_change(project, request)
    return request


def preview_change(project, request):
    if not isinstance(request, dict):
        raise ValueError("Change request must be a JSON object")
    payload = {k: v for k, v in request.items() if k != "id"}
    if request.get("id") != sha(encoded(payload)) or request.get("schema_version") != 1:
        raise ValueError("Invalid or modified change request")
    if (request["project_id"] != project["id"]
            or request["expected_source_sha256"] != digest(project)):
        raise ValueError("Project changed since proposal; create a new review and request")
    key = request["measurement"]
    if (key not in MEASUREMENTS or request["unit"] not in {"in", "mm"}
            or request["old"] != project["measurements"][key]
            or request["measurement_status"] != "proposed" or request["status"] != "proposed"
            or not request["rationale"].strip()):
        raise ValueError("Invalid measurement request")
    number(request["value"], "proposed measurement")
    updated = copy.deepcopy(project)
    updated["measurements"][key] = {
        "value": request["value"] / 25.4 if request["unit"] == "mm" else request["value"],
        "status": "proposed", "source": f"Review proposal {request['id']}: {request['rationale']}",
    }
    layout = next((m for m in updated["models"] if m["id"] == "layout"), None)
    if layout is not None:
        state = geometry(updated)["status"]
        layout["status"] = state if state in {"measured", "proposed"} else "unmeasured"
    validate(updated)
    if geometry(updated)["status"] == "invalid":
        raise ValueError("Proposal creates invalid repair geometry")
    return updated


def apply_change(project_path, request, destination, reviewer, accept=False):
    """A journal is written before the source changes; failures remain recoverable.

    This is a local single-writer operation, not a database transaction. A retry
    cannot silently overwrite a partial operation or apply the same request twice.
    """
    from .cut_package import build_package

    if not accept or not reviewer.strip():
        raise ValueError("Applying requires explicit --accept and a named reviewer")
    project_path, destination = Path(project_path), Path(destination)
    project = load(project_path)
    candidate = preview_change(project, request)
    # Fail optional CAD/runtime errors before touching the project.
    build_package(candidate)
    destination.mkdir(parents=True, exist_ok=False)
    journal = {"schema_version": 1, "status": "prepared", "request": request,
               "reviewer": reviewer, "decision": "accepted_for_fix",
               "before_sha256": digest(project), "source_filename": project_path.name,
               "note": "Software correction only; field holds remain independent"}
    atomic_write(destination / "before-project.json", encoded(project).decode())
    atomic_write(destination / "correction.json", encoded(journal).decode())
    try:
        saved = save_revision(project_path, project, candidate, "apply-review-change",
                              f"{reviewer}: {request['rationale']} / request {request['id']}")
        journal.update(status="project_saved", after_sha256=digest(saved), revision=saved["revision"])
        atomic_write(destination / "correction.json", encoded(journal).decode())
        atomic_write(destination / "after-project.json", encoded(saved).decode())
        archive, _ = build_package(saved)
        (destination / "cut-package.zip").write_bytes(archive)
        report = review_package(saved, archive)
        write_review(report, destination)
        journal.update(status="complete", package_sha256=sha(archive), review_id=report["id"],
                       revalidation_summary=report["summary"])
        atomic_write(destination / "correction.json", encoded(journal).decode())
    except Exception as error:
        journal.update(status="incomplete", error=str(error),
                       recovery="Inspect before-project.json and current project; do not replay blindly")
        atomic_write(destination / "correction.json", encoded(journal).decode())
        raise
    return journal


def load_request(path):
    return decode(Path(path).read_bytes())
