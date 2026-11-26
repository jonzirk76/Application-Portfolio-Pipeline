"""Reproducible defect generator and portable evidence bundle, using isolated copies."""

import copy
import csv
import io
import zipfile
from pathlib import Path

from .cut_package import build_package
from .model import digest, load, validate
from .report import write_report
from .review import decode, encoded, read_package, review_package, sha, write_review
from .review_changes import apply_change, propose_change


def zip_files(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    return buffer.getvalue()


def mutate_package(data, defect, rehash=True):
    """Deliberately wrong outputs, including semantic defects with valid hashes."""
    import ezdxf

    files = dict(read_package(data).files)
    manifest = decode(files["manifest.json"])
    if defect == "csv":
        stream = io.StringIO(files["cut-list.csv"].decode())
        reader = csv.DictReader(stream)
        rows = list(reader)
        row = next(r for r in rows if (r["stage"], r["id"]) == ("drywall", "repair-top"))
        row["height"] = str(float(row["height"]) + 1)
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=reader.fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        files["cut-list.csv"] = out.getvalue().encode()
    elif defect == "dxf":
        drawing = next(r for r in manifest["drawings"]
                       if (r["stage"], r["id"]) == ("drywall", "repair-top"))
        name = drawing["files"]["dxf"]
        doc = ezdxf.read(io.StringIO(files[name].decode()))
        line = doc.modelspace().query('LWPOLYLINE[layer=="W-CUT"]')[0]
        points = list(line.get_points("xy"))
        top = max(y for x, y in points)
        line.set_points([(x, y + 1 if y == top else y) for x, y in points], format="xy")
        out = io.StringIO()
        doc.write(out)
        files[name] = out.getvalue().encode()
    else:
        raise ValueError("Unknown demonstration mutation")
    if rehash:
        manifest["artifacts"] = {name: sha(files[name]) for name in manifest["artifacts"]}
        files["manifest.json"] = encoded(manifest)
    return zip_files(files)


def write_case(destination, project, archive):
    destination.mkdir(parents=True, exist_ok=True)
    source = destination / "inputs/current-project.json"
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_bytes(encoded(project))
    write_report(project, destination, source)
    (destination / "cut-package.zip").write_bytes(archive)
    package = read_package(archive)
    (destination / "cut-package.json").write_bytes(encoded({**package.manifest,
                                                          "archive_sha256": sha(archive)}))
    # These inputs are generated locally by this demo, never imported SVGs.
    for name, data in package.files.items():
        path = destination / "artifacts" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    report = review_package(project, archive)
    write_review(report, destination)
    return report


def run_demo(source, destination):
    source, destination = Path(source), Path(destination)
    baseline = load(source)
    original_bytes = source.read_bytes()
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "source-project.json").write_bytes(original_bytes)
    provenance = {"source_filename": source.name, "project_id": baseline["id"],
                  "revision": baseline["revision"], "source_sha256": digest(baseline),
                  "raw_file_sha256": sha(original_bytes),
                  "purpose": "Independent portfolio demonstration; mutations are synthetic proposals"}
    source_provenance = source.parent / "provenance.json"
    if source_provenance.exists():
        origin = decode(source_provenance.read_bytes())
        if origin.get("raw_file_sha256") == sha(original_bytes):
            provenance["source_commit"] = origin.get("commit")
            provenance["source_path"] = origin.get("source")
    (destination / "provenance.json").write_bytes(encoded(provenance))
    a, _ = build_package(baseline)
    revised = copy.deepcopy(baseline)
    revised["revision"] += 1
    revised["measurements"]["patch_height"] = {
        "value": 39, "status": "proposed", "source": "SYNTHETIC demo: 38 to 39 inch proposed height"}
    revised["history"].append({"revision": revised["revision"], "at": "2026-11-26T00:00:00+00:00",
                               "action": "synthetic-review-demo", "evidence": "Synthetic proposal, not field measurement",
                               "previous_sha256": digest(baseline)})
    validate(revised)
    b, _ = build_package(revised)
    reports = {}
    for case, project, archive in (
        ("clean", baseline, a), ("stale", revised, a),
        ("csv", revised, mutate_package(b, "csv")),
        ("dxf", revised, mutate_package(b, "dxf")),
        ("integrity", revised, mutate_package(b, "csv", rehash=False)),
    ):
        reports[case] = write_case(destination / case, project, archive)
    report = reports["stale"]
    finding = next(f for f in report["findings"] if f["rule"] == "REV-001")
    request = propose_change(revised, report, finding["occurrence_id"], "patch_height", 38.5,
                             "in", "SYNTHETIC reviewer example: revise proposed coverage to 38.5 inches")
    (destination / "request.json").write_bytes(encoded(request))
    working = destination / "working-project.json"
    working.write_bytes(encoded(revised))
    correction = apply_change(working, request, destination / "operation",
                              "Scripted demo reviewer (not owner acceptance)", accept=True)
    corrected = load(working)
    archive = (destination / "operation/cut-package.zip").read_bytes()
    reports["corrected"] = write_case(destination / "corrected", corrected, archive)
    (destination / "corrected/correction.json").write_bytes(encoded(correction))
    for case in reports:
        if case != "corrected":
            (destination / case / "correction.json").write_bytes(encoded({
                "status": "historical_input", "note": "See corrected case for accepted synthetic request"}))
    # Link historical occurrences to the later pass without rewriting their results.
    resolved = []
    for case, before in reports.items():
        if case == "corrected":
            continue
        passes = {f["key"]: f for f in reports["corrected"]["findings"] if f["result"] == "pass"}
        for finding in before["findings"]:
            if finding["result"] == "fail" and finding["key"] in passes:
                resolved.append({"case": case, "before_occurrence_id": finding["occurrence_id"],
                                 "after_occurrence_id": passes[finding["key"]]["occurrence_id"],
                                 "disposition": "resolved_by_revalidation",
                                 "note": "Replacement package revalidated; original artifact remains unchanged"})
    (destination / "resolutions.json").write_bytes(encoded(resolved))
    (destination / "index.json").write_bytes(encoded({
        "schema_version": 1, "cases": {name: report["summary"] for name, report in reports.items()},
        "provenance": provenance, "correction": correction,
    }))
    (destination / "README.md").write_text(
        "# Engineering package review demonstration\n\n"
        "All dimension changes and reviewer decisions in this bundle are synthetic. "
        "The source residential record is preserved in source-project.json.\n\n"
        "Cases: clean, stale, csv, dxf, integrity and corrected. Each includes its "
        "current project, original reviewed ZIP, JSON/Markdown review and artifact evidence. "
        "CSV/DXF semantic defects have recomputed hashes; integrity does not.\n\n"
        "The synthetic proposal changes height 38 to 39 inches, then the accepted "
        "request changes it to 38.5. Top board heights are 13.75, 14.75 and 14.25 inches. "
        "Backing cuts and field holds remain unchanged. The complete correction journal "
        "is in operation/correction.json; resolutions.json links previous failures to "
        "replacement-package passes without changing historical reports.\n\n"
        "Report output is deterministic for identical inputs. A new demo execution "
        "records a new correction timestamp in the copied project's revision history, "
        "so its corrected source and bundle hashes change.\n"
    )
    bundle = {str(path.relative_to(destination)): path.read_bytes()
              for path in destination.rglob("*")
              if path.is_file() and ".history" not in path.parts}
    bundle["bundle-manifest.json"] = encoded({"schema_version": 1,
                                             "artifacts": {name: sha(data) for name, data in bundle.items()}})
    (destination / "review-bundle.zip").write_bytes(zip_files(bundle))
    if source.read_bytes() != original_bytes:
        raise RuntimeError("Demonstration source changed unexpectedly")
    return reports
