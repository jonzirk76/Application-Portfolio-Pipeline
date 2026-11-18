"""Cut drawing packages using the enclosure pilot's shared DXF/SVG sheet renderer."""

import hashlib
import io
import json
import sys
import tempfile
import zipfile
from pathlib import Path

from .cuts import cut_lists
from .model import digest, validate
from .report import write_report


def build_package(p):
    validate(p)
    # Reuse the existing renderer and its pinned ezdxf/IfcOpenShell environment.
    drafting_root = Path(__file__).resolve().parents[2] / 'fluidstack-change-auditor'
    sys.path.insert(0, str(drafting_root))
    try:
        from enclosure.drawings import COLORS, Sheet
    finally:
        sys.path.remove(str(drafting_root))
    cuts = cut_lists(p)
    files, drawings, omitted = {}, [], []
    with tempfile.TemporaryDirectory() as temp:
        write_report(p, temp, Path('project.json'))
        for name in ('bom.csv', 'cut-list.csv'):
            files[name] = (Path(temp) / name).read_bytes()
    files['project.json'] = (json.dumps(p, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    files['cut-lists.json'] = (json.dumps(cuts, indent=2, allow_nan=False) + '\n').encode()
    for stage in ('drywall', 'cardboard', 'later'):
        for row in cuts[stage]:
            if row['status'] in ('unknown', 'invalid', 'not_required') or None in (row['width'], row['height']):
                omitted.append({'stage': stage, 'id': row['id'], 'status': row['status'],
                                'missing': row.get('missing', [])})
                continue
            w, h = row['width'], row['height']
            sheet_id = f"{stage}-{row['id']}"
            sheet = Sheet(f"{row['title']} / {stage.upper()}", sheet_id, str(p['revision']), digest(p),
                          width=max(40, w + 18), height=max(35, h + 18), annotation_scale=0.25,
                          subtitle='GARAGE REPAIR / PROPOSED CUT STUDY / QTY ' + str(row['quantity']),
                          colors={**COLORS, 'W-CUT': '#a5752b', 'W-DRYWALL-MARK': '#27564a'})
            x, y = 8, 8
            sheet.rect(x, y, w, h, 'W-CUT')
            sheet.dimension((x, y), (x+w, y), (x, y-2.5))
            sheet.dimension((x, y), (x, y+h), (x-2.5, y), True)
            if stage == 'cardboard' and row['id'] != 'temporary-cover':
                margins = row['margins']
                sheet.rect(x+margins['left'], y+margins['bottom'],
                           row['nominal_width'], row['nominal_height'], 'W-DRYWALL-MARK')
                sheet.text(x, y+h+2, 'GREEN: ACTUAL DRYWALL OUTLINE TO MARK', 0.55)
                sheet.text(x, y+h+1, 'AMBER: CARDBOARD CUT / TAPE MARGINS', 0.55)
            else:
                sheet.text(x, y+h+1, 'AMBER: CUT OUTLINE', 0.55)
            sheet.text(2, 5, 'DXF MODEL SPACE 1:1 INCHES / SVG IS A DIMENSIONED PREVIEW', 0.5)
            # ezdxf 1.4.5 discovers some CLASS records from a hash-randomized set.
            # Populate and order them before writing so fresh processes agree.
            # This normalizes cut packages without changing enclosure defaults.
            sheet.doc.commit_pending_changes()
            sheet.doc.classes.add_required_classes(sheet.doc.dxfversion)
            registered = sheet.doc.classes.classes
            sheet.doc.classes.classes = dict(sorted(registered.items()))
            names = {}
            for ext, data in sheet.export().items():
                name = f'drawings/{sheet_id}.{ext}'
                files[name] = data
                names[ext] = name
            drawings.append({'stage': stage, 'id': row['id'], 'width': w, 'height': h, 'files': names})
    files['README.md'] = (
        f"# Garage cut drawing package — revision {p['revision']}\n\n"
        f"Canonical source SHA-256: {digest(p)}\n\n"
        "DXF model space uses inches at 1:1. SVGs are dimensioned review previews; "
        "their page scaling is not a full-size cutting template.\n\n"
        "Cardboard sheets include tape margins only on edges meeting existing drywall. "
        "W-CUT is the outer cardboard cut; W-DRYWALL-MARK is the actual drywall outline "
        "to draw inside it. Access-facing edges have no added tape margin. Cover size "
        "already includes its design overlap and gets no extra tape allowance.\n\n"
        "The cardboard list may use sourced provisional study settings where canonical "
        "field dimensions are unset. See study_inputs in cut-lists.json/CSV. Drywall "
        "drawings use canonical design dimensions only. Omitted/unresolved parts are "
        "listed in manifest.json; no missing dimension is substituted into a drywall drawing.\n\n"
        "This is a proposed cut study. Sheet nesting, kerf/waste, usable stock and purchase "
        "quantities remain to determine. No construction completion or field fit is inferred.\n\n"
        "Renderer: pilots/fluidstack-change-auditor/enclosure/drawings.py (Sheet), using "
        "the existing pinned ezdxf environment.\n"
    ).encode()
    manifest = {'project_id': p['id'], 'revision': p['revision'], 'source_sha256': digest(p),
                'units': 'in', 'status': 'proposed', 'drawings': drawings, 'omitted': omitted,
                'renderer': 'fluidstack-change-auditor/enclosure/drawings.py:Sheet',
                'artifacts': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as package:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            package.writestr(info, data)
    return archive.getvalue(), manifest


def write_package(p, path):
    data, manifest = build_package(p)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    metadata = {**manifest, 'archive_sha256': hashlib.sha256(data).hexdigest(), 'file': path.name}
    path.with_suffix('.json').write_text(json.dumps(metadata, indent=2) + '\n')
    return metadata
