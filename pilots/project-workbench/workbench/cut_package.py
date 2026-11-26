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
    height_recheck = any(i['id'] == 'coverage-height-recheck' and i['status'] == 'open'
                         for i in p['issues'])
    files, drawings, omitted = {}, [], []
    with tempfile.TemporaryDirectory() as temp:
        write_report(p, temp, Path('project.json'))
        for name in ('bom.csv', 'cut-list.csv', 'inventory.md', 'inventory.csv'):
            files[name] = (Path(temp) / name).read_bytes()
    files['project.json'] = (json.dumps(p, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    files['cut-lists.json'] = (json.dumps(cuts, indent=2, allow_nan=False) + '\n').encode()

    def polygon(sheet, points, x, y, layer):
        placed = [(x+px, y+py) for px, py in points]
        sheet.space.add_lwpolyline(placed, close=True, dxfattribs={'layer': layer})
        vertices = ' '.join(f'{px},{sheet.height-py}' for px, py in placed)
        sheet.svg.append(f'<polygon points="{vertices}" fill="none" '
                         f'stroke="{sheet.colors[layer]}" stroke-width="0.3"/>')
    for stage in ('drywall', 'cardboard', 'backing', 'later', 'stiffeners'):
        for row in cuts.get(stage, []):
            if row['status'] in ('unknown', 'invalid', 'not_required') or None in (row['width'], row['height']):
                omitted.append({'stage': stage, 'id': row['id'], 'status': row['status'],
                                'missing': row.get('missing', [])})
                continue
            w, h = row['width'], row['height']
            sheet_id = f"{stage}-{row['id']}"
            sheet = Sheet(f"{row['title']} / {stage.upper()}", sheet_id, str(p['revision']), digest(p),
                          width=max(40, w + 18), height=max(35, h + 18), annotation_scale=0.25,
                          subtitle='GARAGE REPAIR / PROPOSED CUT STUDY / QTY ' + str(row['quantity']),
                          colors={**COLORS, 'W-CUT': '#a5752b', 'W-DRYWALL-MARK': '#27564a',
                                  'W-ACCESS-MARK': '#27564a', 'W-AFTER-CUT': '#b45234'})
            x, y = 8, 8
            if row.get('outline'):
                polygon(sheet, row['outline'], x, y, 'W-CUT')
            else:
                sheet.rect(x, y, w, h, 'W-CUT')
            sheet.dimension((x, y), (x+w, y), (x, y-2.5))
            sheet.dimension((x, y), (x, y+h), (x-2.5, y), True)
            if stage == 'cardboard' and row['id'] != 'temporary-cover' and any(row['margins'].values()):
                margins = row['margins']
                if row.get('nominal_outline'):
                    polygon(sheet, row['nominal_outline'], x, y, 'W-DRYWALL-MARK')
                else:
                    sheet.rect(x+margins['left'], y+margins['bottom'],
                               row['nominal_width'], row['nominal_height'], 'W-DRYWALL-MARK')
                sheet.text(x, y+h+2, 'GREEN: ACTUAL DRYWALL OUTLINE TO MARK', 0.55)
                sheet.text(x, y+h+1, 'AMBER: CARDBOARD CUT / TAPE MARGINS', 0.55)
            elif not row.get('cut_guide'):
                sheet.text(x, y+h+1, 'AMBER: CUT OUTLINE', 0.55)
            if row.get('opening'):
                opening = row['opening']
                ox, oy = x+opening['x'], y+opening['y']
                layer = 'W-CUT' if stage == 'cardboard' else 'W-ACCESS-MARK'
                sheet.rect(ox, oy, opening['width'], opening['height'], layer)
                sheet.dimension((ox, oy), (ox+opening['width'], oy), (ox, oy-2))
                sheet.dimension((ox, oy), (ox, oy+opening['height']), (ox+opening['width']+2, oy), True)
                # Offsets locate the opening from the actual board, excluding tape margins.
                mx, my = row['margins']['left'], row['margins']['bottom']
                sheet.dimension((x+mx, oy), (ox, oy), (x, oy-4))
                sheet.dimension((x+mx, y+my), (x+mx, oy), (x-5, y), True)
                if row.get('cut_guide'):
                    guide = row['cut_guide']
                    sheet.rect(x+guide['x'], y+guide['y'], guide['width'], guide['height'], 'W-AFTER-CUT')
                    sheet.text(x, y+h+3, 'ATTACH INTACT / INTERNAL LINES ARE MARKS BEFORE ATTACHMENT', 0.45)
                    sheet.text(x, y+h+2, f"GREEN: FINISHED OPENING / RED: {guide['width']:g} X {guide['height']:g} IN AFTER-ATTACH CUT GUIDE", 0.45)
                    sheet.text(x, y+h+1, f"RASP ALLOWANCE {guide['allowance_per_edge']:g} IN PER EDGE / PROPOSED", 0.45)
                else:
                    sheet.text(x, y+h+3, 'CUT FINISHED-SIZE TEMPLATE OPENING / ALSO CHECK INTACT-PANEL CLEARANCE', 0.45)
            if stage == 'stiffeners':
                sheet.text(x, y+h+2, f"PLYWOOD CANDIDATE / {row['thickness']:g} IN THICK / ATTACHMENT TBD", 0.55)
            if stage == 'backing' or row.get('represents') == 'wood':
                thickness = row.get('reference_thickness', row['thickness'])
                sheet.text(x, y+h+2, f"WOOD FACE / {thickness:g} IN REPORTED OR PROPOSED STOCK / ATTACHMENT CHECK SEPARATE", 0.45)
            if row.get('notch'):
                notch = row['notch']
                sheet.text(x, y+h+3, f"L PANEL / {notch['corner'].upper()} DRYWALL NOTCH "
                           f"{notch['width']:g} X {notch['height']:g} IN", 0.55)
                pts = row['nominal_outline']
                a, b, c = (pts[2], pts[3], pts[4]) if row['id'] == 'repair-bottom' else (pts[0], pts[1], pts[2])
                sheet.dimension((x+a[0], y+a[1]), (x+b[0], y+b[1]), (x, y+h+4))
                sheet.dimension((x+b[0], y+b[1]), (x+c[0], y+c[1]), (x+w+3, y), True)
            sheet.text(2, 5, 'DXF MODEL SPACE 1:1 INCHES / SVG IS A DIMENSIONED PREVIEW', 0.5)
            if height_recheck and row['id'] in ('repair-bottom', 'repair-top', 'temporary-cover'):
                sheet.text(2, 4, 'HOLD FINAL BOARD CUTS / RECHECK COVERAGE HEIGHT AND FOOTER DATUM', 0.45)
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
            drawings.append({'stage': stage, 'id': row['id'], 'width': w, 'height': h,
                             'shape': row.get('shape', 'rectangle'), 'outline': row.get('outline'),
                             'opening': row.get('opening'), 'cut_guide': row.get('cut_guide'),
                             'cut_sequence': row.get('cut_sequence'),
                             'files': names})
    sequence_note = ""
    if p.get('repair_strategy', {}).get('layout') == 'single_panel':
        sequence_note = (
            "For a single-panel repair, W-ACCESS-MARK is the FINISHED opening layout and "
            "W-AFTER-CUT is the undersize guide to cut AFTER attachment. Neither is an internal "
            "pre-installation drywall cut. Cardboard uses W-CUT for its finished-size opening. "
            "Confirm that the intact board clears the valve and that cutting can be controlled "
            "without contacting plumbing before using this sequence. Starter cuts remain TBD. The owner also proposes floor-cutting the opening and using "
            "the temporary drywall cover as a handling brace. That alternative is unverified; "
            "cover dimensions, attachment and bracing effectiveness remain TBD.\n\n"
        )
    elif p.get('repair_strategy', {}).get('defer_side_infill_dimensions'):
        sequence_note = (
            "Current design: two straight rectangular repair panels around an 8-inch-high "
            "full-width band. No internal cutout, thin side rails, reinforcing ribs or side "
            "infill cuts now. Temporary cover attaches to the shared left backer and right stud; "
            "its right edge stops at the repair/block-wall boundary. Actual cover overlap/cuts "
            "remain unresolved; the cardboard cover uses its labeled provisional example. "
            "Future permanent access may require top/bottom trimming, left/right backing and "
            "small side drywall pieces, all sized later.\n\n"
        )
    files['README.md'] = (
        f"# Garage cut drawing package — revision {p['revision']}\n\n"
        f"Canonical source SHA-256: {digest(p)}\n\n"
        + ("Initial cleanup cutback is complete; new dimensions await rasping. "
           "These drawings retain earlier planning sizes and pre-cutback datums.\n\n"
           if any(c['id'] == 'post-cutback-survey' and c.get('status') != 'superseded'
                  for c in p.get('site_conditions', [])) else "")
        + "Equipment inventory and its BOM assessments accompany this revision.\n\n"
        + ("HOLD FINAL BOARD CUTS: the owner questions the earlier hole height. "
           "The retained full-coverage envelope includes the footer landing; reconcile "
           "actual opening and coverage datums before final drywall cuts. Backing rows "
           "record the actual cut member faces; their dry fit does not prove fastening.\n\n"
           if height_recheck else "")
        +
        "DXF model space uses inches at 1:1. SVGs are dimensioned review previews; "
        "their page scaling is not a full-size cutting template.\n\n"
        "Cardboard sheets use the per-edge tape margins in cut-lists.json/CSV. "
        "W-CUT is the outer cardboard cut. When all saved margins are zero, this is "
        "the true-size part face; no duplicate outline is drawn. When margins are added, "
        "W-DRYWALL-MARK is the actual drywall outline to draw inside it. Access-facing edges have no added tape margin. The right "
        "repair edge has no extra margin when its saved allowance is zero; panel width "
        "already includes its stud landing. Cover size "
        "already includes its design overlap and gets no extra tape allowance.\n\n"
        "The cardboard list may use sourced provisional study settings where canonical "
        "field dimensions are unset. See study_inputs in cut-lists.json/CSV. Drywall "
        "drawings use canonical design dimensions only. Omitted/unresolved parts are "
        "listed in manifest.json; no missing dimension is substituted into a drywall drawing.\n\n"
        + sequence_note
        + "Backing sheets and their cardboard templates, when present, derive from the "
        "saved backing study. Lists distinguish reported cut dimensions from proposed faces; "
        "measured dimensions and a reported dry fit do not confirm attachment or screw paths. "
        "These are part faces, not stock purchase lengths. Cardboard does not "
        "reproduce the wood thickness.\n\n"
        + "Stiffener sheets, when present, are candidate plywood rib cuts with attachment and "
        "material selection unresolved. Their setbacks reserve only the labeled vertical buffer; "
        "future opening size and crack resistance are unverified.\n\n"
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
