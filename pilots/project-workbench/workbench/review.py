"""Deterministic checks of issued cut packages, independent of CLI and browser.

Only this repository's package contract and rectangular drywall W-CUT contours
are supported. Hash integrity, currency, semantic agreement and field readiness
are separate results. The original archive is never repaired or extracted.
"""

import csv
import hashlib
import io
import json
import math
import stat
import zipfile
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path, PurePosixPath

from .cuts import cut_lists
from .model import access_check, atomic_write, digest, validate

VERSION = "workbench-review/1"
TOLERANCE_IN = "0.001"
MAX_BYTES = 32 * 1024 * 1024
MAX_MEMBERS = 256
STAGES = ("drywall", "cardboard", "backing", "later", "stiffeners")


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def decode(data):
    def invalid(value):
        raise ValueError(f"Non-finite JSON number: {value}")
    return json.loads(data, object_pairs_hook=_pairs, parse_constant=invalid)


@dataclass(frozen=True)
class PackageSnapshot:
    archive_sha256: str
    manifest: dict
    project: dict
    files: dict
    errors: list


@dataclass(frozen=True)
class Finding:
    key: str
    occurrence_id: str
    rule: str
    rule_version: int
    result: str
    severity: str
    stage: str | None
    part_id: str | None
    field: str
    message: str
    expected: object
    observed: object
    evidence: list
    disposition: str


def read_package(data):
    """Read bounded ZIP bytes. Never trust member paths or execute references."""
    if len(data) > MAX_BYTES:
        raise ValueError("Package exceeds 32 MiB compressed limit")
    files = {}
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            infos = archive.infolist()
            if len(infos) > MAX_MEMBERS or sum(i.file_size for i in infos) > MAX_BYTES:
                raise ValueError("Package exceeds member or uncompressed size limit")
            for info in infos:
                name = info.filename
                path = PurePosixPath(name)
                if (not name or path.is_absolute() or ".." in path.parts or "\\" in name
                        or ":" in name or str(path) != name or info.is_dir()
                        or stat.S_ISLNK(info.external_attr >> 16)):
                    raise ValueError("Unsafe or unsupported archive member")
                if name in files:
                    raise ValueError(f"Duplicate archive member: {name}")
                files[name] = archive.read(info)
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as error:
        raise ValueError(f"Unreadable ZIP: {error}") from error
    try:
        manifest = decode(files["manifest.json"])
        project = validate(decode(files["project.json"]))
        if not isinstance(manifest, dict) or not isinstance(manifest["artifacts"], dict):
            raise ValueError("Invalid package manifest")
        errors = []
        if manifest.get("schema_version", 1) != 1:
            errors.append("Unsupported package schema version")
        for name, expected in manifest["artifacts"].items():
            if name not in files or sha(files[name]) != expected:
                errors.append(f"Missing or hash-mismatched artifact: {name}")
        if set(files) != set(manifest["artifacts"]) | {"manifest.json"}:
            errors.append("Archive members and artifact manifest disagree")
        for required in ("project.json", "cut-lists.json", "cut-list.csv"):
            if required not in manifest["artifacts"]:
                errors.append(f"Required artifact not listed: {required}")
        if manifest["units"] != "in":
            errors.append("Package units must be explicit inches")
        if (manifest["project_id"], manifest["revision"], manifest["source_sha256"]) != (
                project["id"], project["revision"], digest(project)):
            errors.append("Embedded project identity does not match manifest")
        cuts = decode(files["cut-lists.json"])
        if (cuts["revision"], cuts["source_sha256"], cuts["units"]) != (
                project["revision"], digest(project), "in"):
            errors.append("Embedded cut-list provenance does not match project")
        keys = [(stage, r["id"]) for stage in STAGES for r in cuts.get(stage, [])]
        if len(set(keys)) != len(keys):
            errors.append("Duplicate cut-list part keys")
        canonical_keys = {(stage, r["id"]) for stage in STAGES
                          for r in cut_lists(project).get(stage, [])}
        if set(keys) != canonical_keys:
            errors.append("Embedded cut-list part references disagree with project")
        drawing_keys = [(r["stage"], r["id"]) for r in manifest["drawings"]]
        omitted_keys = [(r["stage"], r["id"]) for r in manifest["omitted"]]
        if len(set(drawing_keys + omitted_keys)) != len(drawing_keys + omitted_keys):
            errors.append("Duplicate drawing or omitted part keys")
        if set(drawing_keys + omitted_keys) != canonical_keys:
            errors.append("Drawing/omission references disagree with canonical parts")
        artifact_refs = []
        for drawing in manifest["drawings"]:
            for ext in ("dxf", "svg"):
                name = drawing["files"][ext]
                artifact_refs.append(name)
                if (name not in manifest["artifacts"] or name not in files
                        or not name.startswith("drawings/") or not name.endswith("." + ext)):
                    errors.append("Missing or unsupported drawing artifact reference")
        if len(set(artifact_refs)) != len(artifact_refs):
            errors.append("Drawing artifacts cannot be shared between parts")
    except (KeyError, TypeError, AttributeError, UnicodeError) as error:
        raise ValueError(f"Unsupported or incomplete package contract: {error}") from error
    return PackageSnapshot(sha(data), manifest, project, files, sorted(set(errors)))


def _number(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not a dimension")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Dimension must be finite")
    return result


def agrees(a, b):
    _number(a)
    _number(b)
    return abs(Decimal(str(a)) - Decimal(str(b))) <= Decimal(TOLERANCE_IN)


def rectangle(data):
    """Return actual axis-aligned four-vertex contour sizes, not sheet bounds."""
    import ezdxf

    try:
        doc = ezdxf.read(io.StringIO(data.decode("utf-8")))
        audit = doc.audit()
        if audit.has_errors or audit.has_fixes or doc.units != ezdxf.units.IN:
            raise ValueError("DXF must have valid CAD structure and inch units")
        entities = list(doc.modelspace().query('*[layer=="W-CUT"]'))
        if len(entities) != 1 or entities[0].dxftype() != "LWPOLYLINE":
            raise ValueError("Expected exactly one W-CUT polyline")
        contour = entities[0]
        points = list(contour.get_points("xyseb"))
        if (not contour.closed or len(points) != 4
                or any(v != 0 for p in points for v in p[2:])
                or contour.dxf.elevation != 0
                or tuple(contour.dxf.extrusion) != (0, 0, 1)):
            raise ValueError("Expected a planar closed four-corner contour without bulges")
        xy = [(float(p[0]), float(p[1])) for p in points]
        for x, y in xy:
            _number(x)
            _number(y)
        xs, ys = sorted({p[0] for p in xy}), sorted({p[1] for p in xy})
        if len(xs) != 2 or len(ys) != 2 or set(xy) != {(x, y) for x in xs for y in ys}:
            raise ValueError("Contour is not an axis-aligned rectangle")
        if any((a[0] == b[0]) == (a[1] == b[1]) for a, b in zip(xy, xy[1:] + xy[:1])):
            raise ValueError("Contour has diagonal or repeated edges")
        return {"width": xs[1] - xs[0], "height": ys[1] - ys[0],
                "units": "in", "handle": contour.dxf.handle, "layer": "W-CUT", "points": xy}
    except (ezdxf.DXFError, UnicodeError) as error:
        raise ValueError(f"Unreadable supported DXF: {error}") from error


def review_package(project, data):
    validate(project)
    package = read_package(data)
    current_hash = digest(project)
    results = []

    def add(rule, result, field, message, expected=None, observed=None,
            stage=None, part=None, evidence=None):
        key = sha(encoded([project["id"], rule, 1, stage, part, field]))
        refs = evidence or [{"artifact": "current_project", "locator": field}]
        for ref in refs:
            name = ref["artifact"]
            ref["sha256"] = (sha(package.files[name]) if name in package.files
                             else current_hash if name == "current_project" else None)
        occurrence = sha(encoded([key, package.archive_sha256, current_hash, result,
                                  expected, observed, refs]))
        results.append(asdict(Finding(
            key, occurrence, rule, 1, result, "error" if result == "fail" else "info",
            stage, part, field, message, expected, observed, refs, "open",
        )))

    add("PKG-001", "fail" if package.errors else "pass", "artifacts",
        "Package integrity and references", [], package.errors,
        evidence=[{"artifact": "manifest.json", "locator": "artifacts"}])
    expected_identity = [project["id"], project["revision"], current_hash]
    observed_identity = [package.project["id"], package.project["revision"],
                         digest(package.project)]
    current = expected_identity == observed_identity
    add("REV-001", "pass" if current else "fail", "source_sha256",
        "Package matches selected project" if current else "Issued package is stale or from another project",
        expected_identity, observed_identity,
        evidence=[{"artifact": "manifest.json", "locator": "source_sha256"},
                  {"artifact": "current_project", "locator": "revision"}])
    ready = current and not package.errors
    rows = []
    csv_error = None
    try:
        reader = csv.DictReader(io.StringIO(package.files["cut-list.csv"].decode()))
        if not {"stage", "id", "width", "height", "quantity", "revision", "source_sha256"}.issubset(
                reader.fieldnames or []):
            raise ValueError("Required CSV columns are missing")
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("Duplicate CSV column")
        rows = list(reader)
        keys = [(r["stage"], r["id"]) for r in rows]
        expected_keys = {(stage, r["id"]) for stage in STAGES
                         for r in cut_lists(project).get(stage, [])}
        if len(set(keys)) != len(keys) or (current and set(keys) != expected_keys):
            raise ValueError("Duplicate, missing or unrecognized CSV part references")
        if any(None in r or any(v is None for v in r.values()) for r in rows):
            raise ValueError("Malformed CSV row")
        if any(r["revision"] != str(package.project["revision"])
               or r["source_sha256"] != digest(package.project) for r in rows):
            raise ValueError("CSV provenance does not match embedded project")
    except (ValueError, UnicodeError, csv.Error, KeyError) as error:
        csv_error = str(error)
    add("CUT-001", "unknown" if not ready else "fail" if csv_error else "pass",
        "references", "Schedule references and provenance", "Unique canonical part references",
        csv_error or "References agree", evidence=[{"artifact": "cut-list.csv", "locator": "header/rows"}])
    cuts = cut_lists(project)
    drawings = {(r["stage"], r["id"]): r for r in package.manifest["drawings"]}
    for stage in STAGES:
        for part in cuts.get(stage, []):
            pid = part["id"]
            supported = (stage == "drywall" and part.get("shape", "rectangle") == "rectangle"
                         and not part.get("opening") and part["width"] is not None
                         and part["height"] is not None and part["status"] not in {"invalid", "unknown", "not_required"})
            if not supported:
                add("DXF-001", "not_applicable", "outline", "Outline outside rectangular drywall scope",
                    stage=stage, part=pid)
                continue
            source = [{"artifact": "current_project", "locator": "measurements.patch_height / patch_width"}]
            expected = {k: part[k] for k in ("width", "height", "quantity")}
            row = next((r for r in rows if (r["stage"], r["id"]) == (stage, pid)), None)
            observed, result = None, "unknown"
            if ready and not csv_error:
                try:
                    observed = {k: _number(row[k]) for k in expected}
                    result = "pass" if (all(agrees(expected[k], observed[k]) for k in ("width", "height"))
                                         and expected["quantity"] == observed["quantity"]) else "fail"
                except (TypeError, ValueError, KeyError):
                    observed, result = {"error": "Missing or invalid numeric cut row"}, "fail"
            add("CUT-001", result, "dimensions", "Cut schedule versus canonical part", expected,
                observed, stage, pid, [{"artifact": "cut-list.csv", "locator": f"{stage}/{pid}",
                                        "row": row}] + source)
            drawing = drawings.get((stage, pid))
            observed, result = None, "unknown"
            name = drawing["files"]["dxf"] if drawing else "missing.dxf"
            refs = [{"artifact": name, "locator": "W-CUT"}] + source
            if ready:
                try:
                    observed = rectangle(package.files[name])
                    refs[0]["locator"] = f"W-CUT/handle:{observed['handle']}"
                    result = "pass" if all(agrees(part[k], observed[k]) for k in ("width", "height")) else "fail"
                except ImportError:
                    observed = {"error": "Optional ezdxf runtime unavailable"}
                except (ValueError, KeyError) as error:
                    observed, result = {"error": str(error)}, "fail"
            add("DXF-001", result, "outline", "DXF contour versus canonical part",
                {k: part[k] for k in ("width", "height")}, observed, stage, pid, refs)
    for issue in project["issues"]:
        if issue["status"] == "open":
            add("FIELD-001", "unknown", f"issues/{issue['id']}", issue["title"],
                "Independent field resolution", issue["evidence"],
                evidence=[{"artifact": "current_project", "locator": f"issues/{issue['id']}"}])
    access = access_check(project)
    add("FIELD-001", "unknown" if access["status"] == "unknown" else
        "fail" if access["status"] == "conflict" else "pass", "access",
        "Existing bounding-box access screening; physical trial remains required",
        observed=access, evidence=[{"artifact": "current_project", "locator": "access"}])
    results.sort(key=lambda f: (f["rule"], f["stage"] or "", f["part_id"] or "", f["field"]))
    summary = {status: sum(f["result"] == status for f in results)
               for status in ("pass", "fail", "unknown", "not_applicable")}
    report = {"schema_version": 1, "engine_version": VERSION,
              "project_id": project["id"], "revision": project["revision"],
              "source_sha256": current_hash, "package_sha256": package.archive_sha256,
              "package_source_sha256": digest(package.project), "units": "in",
              "tolerance_in": TOLERANCE_IN, "findings": results, "summary": summary,
              "scope": "Rectangular drywall cut schedule and DXF contours; no engineering approval"}
    report["id"] = sha(encoded(report))
    return report


def markdown(report):
    lines = ["# Engineering package review", "", f"Review `{report['id']}`",
             f"Project revision {report['revision']} · source `{report['source_sha256']}`",
             "", report["scope"], "", f"Results: {report['summary']}", ""]
    for finding in report["findings"]:
        lines += [f"## {finding['rule']} {finding['result']} {finding['part_id'] or finding['field']}",
                  "", finding["message"], "", "```json",
                  encoded({k: finding[k] for k in ("expected", "observed", "evidence")}).decode().rstrip(),
                  "```", ""]
    return "\n".join(lines)


def write_review(report, destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    atomic_write(destination / "review.json", encoded(report).decode())
    atomic_write(destination / "review.md", markdown(report))
