"""Portable artifacts from one project revision; no server or frontend needed."""

import csv
import io
import json
from html import escape
from pathlib import Path

from .cuts import cut_lists
from .handle import motion_study, motion_svg
from .inventory import inventory_artifacts
from .model import (
    MEASUREMENTS,
    access_check,
    atomic_write,
    digest,
    geometry,
    repair_envelope,
    takeoff,
    task_blockers,
)
from .panels import panel_stiffeners
from .schedule import morning, morning_markdown


def fmt(value):
    return "TBD" if value is None else f"{value:.4f}".rstrip("0").rstrip(".")


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def observation_lines(p):
    observations = p.get("observations", [])
    conditions = p.get("site_conditions", [])
    if not observations and not conditions:
        return []
    lines = [
        "## Recorded field observations",
        "",
        "Existing conditions and proposed changes are separate from the final cutback/access dimensions. "
        "Approximate field reports are useful for planning; they are not final cutting dimensions.",
        "",
        "| Observation | Value (in) | Status | Source |",
        "| --- | --- | --- | --- |",
    ]
    for o in observations:
        quality = "approximate " if o["approximate"] else ""
        lines.append(
            f"| {cell(o['subject'])} | {fmt(o['value'])} | {quality}{o['status']} | {cell(o['source'])} |"
        )
    if conditions:
        lines += ["", "Site context:", ""]
        lines.extend(
            f"- **{cell(c['subject'])}**: {cell(c['value'])} Source: {cell(c['source'])}"
            for c in conditions
        )
    return lines + [""]


def layout_svg(p):
    g = geometry(p)
    footprint = repair_envelope(p)
    left_object = next(
        (
            c["value"].split(";")[0]
            for c in p.get("site_conditions", [])
            if c["id"] == "left-obstruction"
        ),
        "Object",
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 800" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(p["title"])} — repair layout</title>',
        '<desc id="desc">Wall elevation and access model. Unmeasured geometry is explicitly symbolic.</desc>',
        '<rect width="1100" height="800" fill="#f5f3ec"/>',
    ]

    def text(x, y, label, size=16, fill="#223b38"):
        parts.append(
            f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{fill}">{escape(label)}</text>'
        )

    def rect(x, y, w, h, fill, stroke="#526d68", dashed=False):
        dash = ' stroke-dasharray="8 5"' if dashed else ""
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>'
        )

    text(40, 45, "GARAGE WALL / REPAIR WORKSPACE", 25)
    text(40, 76, f"Revision {p['revision']} · source {digest(p)[:16]} · geometry in inches", 14)
    text(660, 130, "CURRENT INTENT", 20)
    l_pair = p.get("repair_strategy", {}).get("layout") == "two_l_panels"
    single = p.get("repair_strategy", {}).get("layout") == "single_panel"
    for index, line in enumerate(
        (["Two L-shaped repair boards.", "Small valve-access opening.",
          "Access cover / attachments TBD.", "Enlarge access later by cutting."] if l_pair else
         ["One full-height repair panel.", "Attach intact, then cut access.",
          "8 in finished opening; cover TBD.", "Verify valve and tool clearance."] if single else [
            "Patch the majority of the opening.",
            "Retain a clear access rough opening.",
            "Temporary screwed-on drywall cover.",
            "Develop the future access assembly later.",
        ])
    ):
        text(660, 165 + index * 28, line)
    text(660, 325, "PHOTO / OWNER CONTEXT", 20)
    for index, line in enumerate(
        [
            "Valve on exposed vertical pipe.",
            f"PVC piping right; {left_object.lower()} left.",
            "Tight corner: measure hand/tool approach.",
            "Back face and hidden obstructions unknown.",
        ]
    ):
        text(660, 360 + index * 28, line)
    text(660, 520, f"ACCESS SCREEN: {access_check(p)['status'].upper()}", 19)
    text(660, 555, "Operation · service · panel removal", 16)
    text(660, 585, "Physical trial remains necessary.", 16)
    if "pieces" not in g and footprint["status"] != "unknown":
        scale = min(420 / footprint["width"], 470 / footprint["height"])
        w, h = footprint["width"] * scale, footprint["height"] * scale
        left, bottom = 230, 650
        rect(left, bottom - h, w, h, "#dfe4de", dashed=True)
        text(75, 130, "PRELIMINARY REPAIR ENVELOPE", 20)
        text(left, bottom - h - 18, f"{fmt(footprint['width'])} in wide", 16)
        text(70, bottom - h / 2, f"{fmt(footprint['height'])} in high", 16)
        text(390, 255, "Access opening:", 17)
        access_size = p["measurements"]
        text(390, 283, f"{fmt(access_size['opening_width']['value'])} × {fmt(access_size['opening_height']['value'])} in / position TBD", 16)
        staged = p.get("repair_strategy", {}).get("layout") == "top_bottom_deferred_sides"
        text(390, 340, "Single repair panel" if single else "Two L-shaped boards" if l_pair else "Upper / lower boards" if staged else "No board subdivision", 16)
        text(390, 368, "Access cover still TBD." if single or l_pair else "Opening height still TBD." if staged else "or cover size selected.", 16)
        text(75, 685, f"Gross area per layer: {fmt(footprint['gross_area_ft2_per_layer'])} ft²")
        text(75, 710, f"Envelope: {footprint['status']} · not the fixed-board net area")
        if g["errors"]:
            text(75, 735, "INVALID ACCESS LAYOUT — review report", 16, "#a12d22")
    elif "pieces" not in g:
        rect(65, 130, 520, 520, "#dfe4de", dashed=True)
        rect(190, 310, 270, 200, "#fff0ce", "#a56c16", dashed=True)
        text(105, 190, "FIXED PATCH — size TBD", 20)
        text(215, 365, "RETAIN ACCESS", 19)
        text(225, 398, "size / position TBD")
        text(90, 610, "Symbolic arrangement; no dimensions inferred.", 16)
        if g["errors"]:
            text(65, 685, "INVALID LAYOUT — review report errors", 18, "#a12d22")
    else:
        scale = min(510 / g["width"], 500 / g["height"])
        left, bottom = 75, 650

        def project(r, fill, stroke="#526d68", dashed=False):
            if r.get("points"):
                points = ' '.join(f"{left+px*scale},{bottom-py*scale}" for px, py in r["points"])
                parts.append(f'<polygon points="{points}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
                for hole in r.get("holes", []):
                    points = ' '.join(f"{left+px*scale},{bottom-py*scale}" for px, py in hole)
                    parts.append(f'<polygon points="{points}" fill="#fff0ce" stroke="#a56c16" stroke-width="2"/>')
                return
            rect(
                left + r["x"] * scale,
                bottom - (r["y"] + r["height"]) * scale,
                r["width"] * scale,
                r["height"] * scale,
                fill,
                stroke,
                dashed,
            )

        rect(left, bottom - g["height"] * scale, g["width"] * scale, g["height"] * scale, "#fff0ce")
        for r in g["pieces"]:
            project(r, "#d1ded8")
        for r in g.get("later_pieces", []):
            project(r, "none", "#8e917d", True)
        for r in panel_stiffeners(p)["pieces"]:
            project(r, "none", "#73528b", True)
        if g["cover"]:
            project(g["cover"], "none", "#a56c16", True)
        for obstacle in p["access"]["obstacles"]:
            project(obstacle["box"], "none", "#a12d22", True)
        for envelope in p["access"]["envelopes"].values():
            if envelope["box"]:
                project(envelope["box"], "none", "#3066a3", True)
        text(75, 685, f"Cutback {fmt(g['width'])} × {fmt(g['height'])} in · {g['status']}")
        o = g["opening"]
        text(
            75,
            710,
            f"Opening {fmt(o['width'])} × {fmt(o['height'])} in at ({fmt(o['x'])}, {fmt(o['y'])})",
        )
    text(
        40,
        755,
        "Green: fixed board · amber: access / cover · red: obstacle projection · blue: clearance envelope",
        14,
    )
    text(
        40,
        780,
        "Layout study, not a cutting or fastening plan. Actual edge supports and wall assembly remain to be verified.",
        14,
    )
    return "\n".join(parts) + "\n</svg>\n"


def preliminary_markdown(p):
    if p.get("repair_strategy", {}).get("defer_side_infill_dimensions"):
        g, cuts = geometry(p), cut_lists(p)
        panels = cuts["drywall"][:2]
        opening = g.get("opening", {})
        return "\n".join([
            f"# Preliminary rectangular repair — {p['title']}", "",
            f"Revision {p['revision']} · source SHA-256 `{digest(p)}`", "",
            "Two rectangular repair boards above/below the full-width band; no side pieces now. "
            "Use straight shop-cut band-facing edges. Keep screws exposed and finishing deferred.", "",
            "| Panel | Width × height (in) |", "| --- | --- |",
            *[f"| {r['title']} | {fmt(r['width'])} × {fmt(r['height'])} |" for r in panels], "",
            f"Clear access band **{fmt(opening.get('width'))} × {fmt(opening.get('height'))} in**, "
            f"bottom **{fmt(opening.get('y'))} in** above the panel bottom. "
            "The panel blanks include the right-stud landing; the clear opening ends at its side face.", "",
            f"Initial repair-board area **{fmt(g.get('fixed_area'))} ft²**. "
            "No internal cutout, narrow rails, offset reinforcing ribs or handling cover are needed for these rectangles.", "",
            "A separate removable drywall cover attaches to the shared left backer and right stud. "
            "Its right edge ends at the repair/block-wall boundary, covering the full stud landing. "
            "Left/top/bottom overlap o gives width W+o and height h+2o. Overlap, fasteners and actual "
            "cover cuts remain TBD. The cardboard cover uses a labeled provisional 1-inch example only.", "",
            "Keep the shortened left backer and above-pipe header study. Confirm support landings, "
            "pipe clearance, driver access and cover removal in a physical trial. Existing leak/dryness "
            "and handle reversal evidence is retained; no installed access trial is inferred.", "",
            "After permanent access is chosen, trim top and/or bottom as needed, add left/right access "
            "backing and backing for small side drywall pieces. Future widths, heights, cuts and quantities "
            "remain unknown; the previous 8-inch-square target is superseded.", "",
            "[Cut list](cut-list.csv) · [BOM](bom.csv) · [Layout](layout.svg) · [Inventory](inventory.md)", "",
        ])
    if p.get("repair_strategy", {}).get("layout") == "single_panel":
        g, cuts = geometry(p), cut_lists(p)
        row = cuts["drywall"][0]
        guide = row.get("cut_guide") or {}
        opening = g.get("opening", {})
        return "\n".join([
            f"# Preliminary single-panel repair — {p['title']}", "",
            f"Revision {p['revision']} · source SHA-256 `{digest(p)}`", "",
            f"One intact **{fmt(row['width'])} × {fmt(row['height'])} in** drywall blank. "
            "Finished installed geometry has one internal opening and no internal panel seams.", "",
            f"Finished opening **{fmt(opening.get('width'))} × {fmt(opening.get('height'))} in**, "
            f"left **{fmt(opening.get('x'))} in**, bottom **{fmt(opening.get('y'))} in**. "
            f"After-attachment cut guide **{fmt(guide.get('width'))} × {fmt(guide.get('height'))} in**; "
            f"provisional rasp allowance **{fmt(guide.get('allowance_per_edge'))} in per edge**.", "",
            "Cut the finished opening in the cardboard template and trial real valve/grip access. "
            "Separately check that an intact 5/8-inch board can seat without touching the valve. "
            "Mark both lines on the actual board while flat; any starter cut must stay within the waste. "
            "Confirm supports, screw paths and protected cutting access before attaching the intact blank. "
            "Cut after attachment using controlled depth and outward waste removal; do not lever waste "
            "against the retained narrow sides or plumbing. Rasp to the finished line. Starter details and "
            "tool paths remain unverified; do not commit to blind cutting when clearance is unknown.", "",
            "Alternative under review: cut the opening flat on the floor, then attach the temporary "
            "removable drywall cover as installation reinforcement. This avoids concealed cuts, but "
            "cover size, attachment and handling strength are unverified. Do not rely on it as a brace "
            "until a detail transfers handling loads without damaging the narrow rails or obstructing mounting.", "",
            f"Gross blank area **{fmt((g.get('width', 0)*g.get('height', 0))/144)} ft²**; "
            f"net board after opening **{fmt(g.get('fixed_area'))} ft²**. "
            "Neither establishes sheet count, waste allowance or usable inventory.", "",
            "Keep the shortened left backer and header above the upper pipe as provisional studies. "
            "The two offset ribs remain optional study candidates on this one panel; attachment and physical "
            "clearance are unverified. The narrow side rails still need careful handling on later removal. "
            "Final cover, overlap and attachments remain TBD; keep screw heads exposed and defer finishing.", "",
            "[Cut list](cut-list.csv) · [BOM](bom.csv) · [Layout](layout.svg) · [Inventory](inventory.md)", "",
        ])
    if p.get("repair_strategy", {}).get("layout") == "two_l_panels":
        m, g = p["measurements"], geometry(p)
        backing = p.get("repair_strategy", {}).get("backing_design")
        backing_note = (
            "Cavity study: upper elbow turns left into the wall, reusing the earlier approximately "
            f"{fmt(backing['pipe_top_gap'])} in top-tangent gap below the provisional panel top. "
            "The shortened left backer stops below that pipe crossing; the header sits above it "
            "and overlaps the panel top, with the existing stud supporting the right corner. "
            "Sections, depth, gaps and fastening are provisional study parameters, not selected stock cuts."
            if backing else "Header/backer geometry remains to register around the horizontal pipe."
        )
        ribs = panel_stiffeners(p)
        rib_note = (
            f"Panel stiffeners: **two proposed ribs** (placement {ribs['status']}), offset "
            f"{fmt(p['repair_strategy']['panel_stiffeners']['setback'])} in above/below the opening. "
            "They attach to the individual panels, leaving a vertical cutting buffer; future access dimensions "
            "and lateral enlargement remain undecided. See the stiffener cut-list rows for candidate stock cuts. "
            "Material, attachment, real plumbing clearance and crack performance are unverified. The seam ends "
            "at the opening corners remain a separate review before finishing."
            if p.get("repair_strategy", {}).get("panel_stiffeners") else ""
        )
        blanks = ["| Panel | Rectangular blank (in) | Corner notch (in) |", "| --- | --- | --- |"]
        for row in cut_lists(p)["drywall"][:2]:
            notch = row.get("notch", {})
            blanks.append(f"| {row['title']} | {fmt(row['width'])} × {fmt(row['height'])} | "
                          f"{fmt(notch.get('width'))} × {fmt(notch.get('height'))} |")
        return "\n".join([
            f"# Preliminary L-panel repair — {p['title']}", "",
            f"Revision {p['revision']} · source SHA-256 `{digest(p)}`", "",
            f"Provisional full coverage: **{fmt(m['patch_width']['value'])} × {fmt(m['patch_height']['value'])} in**. "
            "This includes the right-stud fastening region and bottom support; right edge meets the perpendicular block wall.", "",
            f"Retained access target: **{fmt(m['opening_width']['value'])} × {fmt(m['opening_height']['value'])} in**. "
            f"Left offset {fmt(m['opening_x']['value'])} in; bottom offset {fmt(m['opening_y']['value'])} in. "
            "Locate it from the valve pivot on the new panel outline; include right-side knuckle room and a comfortable full turn.", "",
            "Use two complementary L-shaped boards: lower-left and upper-right. Their horizontal seams "
            "meet opposite corners of the opening. The orientation is a provisional layout choice. "
            "Edge supports, narrow legs, driver approach and final cuts remain to check.", "",
            *blanks, "",
            backing_note, "",
            rib_note, "",
            f"Net repair area: (W × H − w × h) / 144 = **{fmt(g.get('fixed_area'))} ft²**. "
            "This is not rectangular blank area or a purchased-sheet quantity. Blank heights and corner notches depend on opening position; "
            "offcuts, nesting, kerf and waste remain separate.", "",
            "The final access panel, attachment and overlap remain TBD; no cover quantity or drawing is inferred. "
            "Keep screws accessible and finishing deferred. Future access will be enlarged by cutting/cleaning the installed repair "
            "rather than filling the earlier full-width band with new pieces. No later side infill is currently planned.", "",
            "[Cut list](cut-list.csv) · [BOM](bom.csv) · [Layout](layout.svg) · [Inventory](inventory.md)", "",
            "The 3.5 in idealized lever travels down to left through 90 degrees. Bare lever fit is only a screen; "
            "the installed handle/grip and nearby pipe require a physical trial. Valve registration uses the confirmed down-tip "
            "and stud-landing references, with the current opening top provisionally aligned to panel top. The horizontal pipe "
            "uses the earlier top-gap reference as a provisional study registration; verify it for header installation. Cardboard may use labeled example offsets "
            "when unset; drywall diagrams use canonical design values only.", "",
        ])
    footprint = repair_envelope(p)
    lines = [
        f"# Preliminary model and takeoff — {p['title']}",
        "",
        f"Revision {p['revision']} · source SHA-256 `{digest(p)}`",
        "",
        "[Repair envelope drawing](layout.svg) · [Detailed BOM](bom.csv) · [Project summary](summary.md)",
        "",
        "This planning stage uses the outer repair boundary before the retained access "
        "opening is chosen. It does not require invented opening dimensions. "
        "Dimensions retain their measured/proposed provenance in the project record.",
        "",
    ]
    staging = next(
        (c for c in p.get("site_conditions", []) if c["id"] == "initial-repair-stage"),
        None,
    )
    if staging:
        lines += [
            "## Initial repair stage",
            "",
            staging["value"],
            "",
            f"Source: {staging['source']}",
            "",
            "The BOM's fixed-area basis is the two initial rectangular repair boards. "
            "Later side infill is a separate area line and may reuse suitable offcuts; "
            "no offcut stock is assumed. The cover spans the full initial opening, "
            "using the shared left backer and existing right stud. Canonical cut sizes "
            "remain unset until opening height/elevation and cover overlap are chosen. "
            "Future opening width/left offset can remain unknown during the initial repair.",
            "",
        ]
    if footprint["status"] == "unknown":
        lines += ["Repair width/height remain unknown; gross quantities are TBD.", ""]
    else:
        lines += [
            f"Envelope status: **{footprint['status']}**.",
            "",
            "| Planning quantity | Value | Meaning |",
            "| --- | --- | --- |",
            f"| Outer repair boundary | {fmt(footprint['width'])} × {fmt(footprint['height'])} in | Full repair, not access opening |",
            f"| Existing board thickness | {fmt(footprint['drywall_thickness'])} in | Board type/layers remain separate facts |",
            f"| Gross area per modeled layer | {fmt(footprint['gross_area_ft2_per_layer'])} ft² | Before subtracting access or adding separate cover |",
            f"| Outer perimeter | {fmt(footprint['perimeter_in'])} in | Reference length, not a tape or backing order |",
            "",
            "| Edge | Reference run (in) |",
            "| --- | --- |",
        ]
        lines.extend(
            f"| {edge.capitalize()} | {fmt(length)} |"
            for edge, length in footprint["edge_lengths_in"].items()
        )
        lines += [
            "",
            "Edge runs do not include backing end extensions, intersections, cuts, waste or "
            "stock selection. Existing supports and access-cover supports need their own detail.",
            "",
        ]
    handle = motion_study(p)
    if handle["status"] != "unknown":
        lines += [
            "## Existing handle motion",
            "",
            f"[Handle reach drawing](handle-study.svg): {fmt(handle['radius_in'])} in from pivot; "
            f"open at {handle['open_clock']} o'clock, closed at {handle['closed_clock']} o'clock; "
            f"{handle['rotation']} closing through {fmt(handle['sweep_degrees'])} degrees.",
            "",
            handle["meaning"],
            "",
        ]
    lines += [
        "## Quantities that depend on the access layout",
        "",
        "With repair width W and height H, retained access width w and height h, and "
        "uniform surface-cover overlap o (all in inches), the study quantities are:",
        "",
        "- Fixed board net area: (W × H − w × h) / 144 ft² per layer.",
        "- Separate cover net area: (w + 2o) × (h + 2o) / 144 ft² per layer.",
        "- Combined board area: [W × H + 2o(w + h) + 4o²] / 144 ft² for one fixed layer and one cover layer.",
        "",
        "The combined area exceeds the gross footprint when overlap is positive. "
        "A footprint-sized offcut alone is not automatically enough for fixed board plus cover. "
        "Final opening offsets/supports, actual layers and a cutting layout still matter.",
        "",
        "## Next decisions",
        "",
        "- Reuse recorded adjacency/layers; resolve remaining board/repair detail and usable stock.",
        "- Choose and physically trial an access opening and cover with usable valve operation.",
        "- Detail backing, safe fastener locations and repeatable panel removal.",
        "- Carry baseline plumbing/condition evidence forward; record changes and the installed access trial.",
        "",
        "Sheet/offcut purchases, backing stock cuts, screws and finish quantities remain "
        "unknown until those decisions and inventory support them. No waste percentage, "
        "fastener spacing, construction approval or successful access fit is inferred.",
        "",
    ]
    if p.get("repair_strategy", {}).get("layout") == "top_bottom_deferred_sides":
        start = lines.index("## Quantities that depend on the access layout")
        end = lines.index("## Next decisions", start)
        lines[start:end] = [
            "## Quantities that depend on the access layout",
            "",
            "With total repair-panel width W and height H, stud landing s (zero if "
            "not modeled), clear initial width C = W − s, opening height h, future "
            "narrowed opening width w, and cover overlap o (all in inches):",
            "",
            "- Initial upper/lower boards: W × (H − h) / 144 ft². Both blanks are rectangles.",
            "- Initial full-width cover: (C + 2o) × (h + 2o) / 144 ft².",
            "- Later side infill: (W − w) × h / 144 ft²; track separately and reuse suitable offcuts if available.",
            "- Initial board + cover area: [W × (H − h) + (C + 2o) × (h + 2o)] / 144 ft².",
            "",
            "Initial quantities do not require selecting the future opening width. "
            "The cover extends across the full initial gap to the shared left backer "
            "and existing right stud; overlap and fastener landings need their own detail. "
            "Blank area excludes kerf and cutting waste. No offcut yield, purchase-sheet "
            "count or successful physical access trial is assumed.",
            "",
        ]
        landing = p["repair_strategy"].get("right_stud_landing")
        if landing and footprint["status"] != "unknown":
            lines[start + 2:start + 2] = [
                f"Right-stud landing: **{fmt(landing['value'])} in ({landing['status']})**, "
                f"included in the {fmt(footprint['width'])} in panel width. "
                f"Clear width to stud side: **{fmt(footprint['width'] - landing['value'])} in**.",
                "",
                f"Source: {landing['source']}",
                "",
            ]
    return "\n".join(lines)


def worksheet(p):
    lines = [
        f"# Measurement worksheet — {p['title']}",
        "",
        "Record actual values with date, method and evidence. Use inches (CLI also accepts mm).",
        "",
        "Datum: bottom-left of the intended rectangular cutback, on the finished wall face. "
        "x right, y up, z positive out into the garage; negative z is inside the wall.",
        "",
        "Choose and mark the datum on site before measuring offsets; the ragged existing hole is only a reference.",
        "",
        "| Key | What to capture | Current (in) | Status | Source |",
        "| --- | --- | --- | --- | --- |",
    ]
    for key, description in MEASUREMENTS.items():
        m = p["measurements"][key]
        lines.append(
            f"| {key} | {description} | {fmt(m['value'])} | {m['status']} | {cell(m['source'])} |"
        )
    lines += [
        "",
        "Also capture:",
        "",
        "- Wall use/adjacency, layers and material identification; record applicable assembly requirements and their source.",
        "- Actual backing/stud locations, board edge support, and proposed fastener zones relative to pipes and other services.",
        "- Valve center, axis, full handle travel, grip/tool space and approach path; photograph both positions.",
        "- Service needs: which components/tools must pass through the opening and their clearance-inclusive swept box.",
        "- Panel removal: swept box including overlap, hand/tool room and screw-driver approach; document an actual trial.",
        "- Obstacles: bounding boxes for PVC, adjacent equipment, corner and other restrictions in the same datum. "
        "Do not register the valve itself as an obstacle to its intended operating envelope.",
        "- Plumbing repair/leak check, cavity condition and dryness, and evidence before concealment.",
        "- Inventory: available offcuts/sheets and dimensions, hardware, outstanding orders, and already consumed material.",
        "",
        "No scaling from the supplied photograph has been used.",
        "",
    ]
    lines += observation_lines(p)
    return "\n".join(lines)


def write_report(p, out, source):
    out = Path(out)
    if out.resolve() == Path(source).resolve().parent:
        raise ValueError("Use a separate report directory to preserve source files")
    # Fixed output names must never overwrite the canonical project file.
    if Path(source).resolve() in {
        (out / name).resolve()
        for name in (
            "summary.md",
            "bom.csv",
            "worksheet.md",
            "layout.svg",
            "report.json",
            "manifest.json",
            "morning.md",
            "preliminary.md",
            "handle-study.svg",
            "cut-list.csv",
            "inventory.md",
            "inventory.csv",
        )
    }:
        raise ValueError("Report output collides with project source")
    g, access, bom = geometry(p), access_check(p), takeoff(p)
    completed = sum(t["status"] == "done" for t in p["tasks"])
    lines = [
        f"# {p['title']}",
        "",
        f"Revision {p['revision']} · source SHA-256 `{digest(p)}`",
        "",
        p["intent"],
        "",
        f"Progress: {completed}/{len(p['tasks'])} tasks recorded complete "
        "(task count, not a weighted construction percentage).",
        "",
        f"Layout: **{g['status']}**. Access feasibility: **{access['status']}**.",
        "",
        "[Preliminary model/takeoff](preliminary.md) · [Morning work plan](morning.md) · [Inventory](inventory.md) · [Inventory CSV](inventory.csv) · [Layout](layout.svg) · [Measurement worksheet](worksheet.md) · [Cut list CSV](cut-list.csv) · [BOM CSV](bom.csv) · [Full report](report.json)",
        "",
        "Scheduling: provisional scopes of about one hour; about two hours of work each "
        "available morning. Actual effort is recorded separately. See the morning work "
        "plan for dependencies and carryover; no completion date is committed.",
        "",
        "## Next available work",
        "",
    ]
    ready = [t for t in p["tasks"] if t["status"] != "done"
             and t.get("applicability") != "superseded" and not task_blockers(p, t)]
    lines.extend(f"- {t['id']}: {t['title']} ({t['status']})" for t in ready)
    lines += [""] + observation_lines(p)
    if any(c["id"] == "post-cutback-survey" and c.get("status") != "superseded" for c in p.get("site_conditions", [])):
        lines += ["Initial cutback is complete. Retained geometry uses pre-cutback references "
                  "and earlier planning sizes; final opening measurements await rasping.", ""]
    lines += [
        "",
        "## Progress and dependencies",
        "",
        "| Task | Phase | State | Waiting on | Evidence |",
        "| --- | --- | --- | --- | --- |",
    ]
    for t in p["tasks"]:
        lines.append(
            f"| {cell(t['id'] + ': ' + t['title'])} | {t['phase']} | {t['status']} | {cell(', '.join(task_blockers(p, t)))} | {cell(t['evidence'])} |"
        )
    lines += [
        "",
        "## Materials",
        "",
        "TBD means unknown, including stock that has not been inventoried. "
        "Area takeoff excludes waste; it does not establish sheet purchases or a cutting layout. "
        "A recorded quantity/specification is not material approval.",
        "",
        "Stock is currently available material; consumed is cumulative use, ordered is outstanding supply. "
        "Remaining = max(required − consumed, 0); to buy = max(remaining − on hand − ordered, 0). "
        "Any missing input keeps the dependent result unknown.",
        "",
        "| Item | Phase | Required | Unit | Qty basis/status | Available | Ordered | Used | To buy | Specification | Inventory review |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for b in bom:
        lines.append(
            "| "
            + " | ".join(
                cell(v)
                for v in (
                    f"{b['id']}: {b['title']}",
                    b["phase"],
                    fmt(b["required"]),
                    b["unit"],
                    f"{b['basis']}/{b['quantity_status']}",
                    fmt(b["on_hand"]),
                    fmt(b["ordered"]),
                    fmt(b["consumed"]),
                    fmt(b["to_buy"]),
                    b["specification"] or "TBD",
                    b["inventory_review"],
                )
            )
            + " |"
        )
    lines += ["", "## Issues", ""]
    for issue in p["issues"]:
        lines.append(
            f"- **{issue['id']} · {issue['status']}**: {issue['title']} "
            f"Blocks: {', '.join(issue['blocks']) or 'none'}. "
            f"{issue['resolution'] if issue['status'] == 'resolved' else issue['evidence']}"
        )
    lines += ["", "## Access screening", "", access["meaning"], ""]
    for check in access["checks"]:
        reasons = (
            "; ".join(check["reasons"] + check["unknowns"])
            or "No modeled interference; physically verify"
        )
        lines.append(f"- {check['purpose']}: **{check['status']}** — {reasons}")
    for error in g["errors"]:
        lines.append(f"- Layout error: {error}")
    lines += ["", "## Associated models and evidence", ""]
    for model in p["models"]:
        lines.append(
            f"- {model['id']}: {model['title']} · {model['status']} · `{model['uri']}` · {model['source']}"
        )
    lines += [
        "",
        "The uploaded photo is described in the project evidence register; the chat attachment "
        "is not copied into the repository. Generated artifacts are bound to the source hash. "
        "Model links are references and are not automatically checked for existence or external revisions.",
        "",
    ]
    report = {
        "project_id": p["id"],
        "revision": p["revision"],
        "source_sha256": digest(p),
        "geometry": g,
        "handle_motion": motion_study(p),
        "repair_envelope": repair_envelope(p),
        "access": access,
        "bom": bom,
        "panel_stiffeners": panel_stiffeners(p),
        "inventory": p.get("inventory", []),
        "cut_lists": cut_lists(p),
        "morning": morning(p),
        "project": p,
    }
    buffer = io.StringIO()
    fields = [
        "id",
        "title",
        "phase",
        "required",
        "unit",
        "basis",
        "quantity_status",
        "on_hand",
        "ordered",
        "consumed",
        "remaining",
        "to_buy",
        "inventory_review",
        "specification",
        "source",
        "task_ids",
        "model_ids",
    ]
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in bom:
        export = {k: ("TBD" if v is None else v) for k, v in row.items()}
        for key in ("task_ids", "model_ids"):
            export[key] = ";".join(row[key])
        # Spreadsheet formula injection applies to text fields even in quoted CSV.
        for key, value in export.items():
            if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
                export[key] = "'" + value
        writer.writerow(export)
    outputs = {
        **inventory_artifacts(p),
        "summary.md": "\n".join(lines),
        "worksheet.md": worksheet(p),
        "layout.svg": layout_svg(p),
        "bom.csv": buffer.getvalue(),
        "report.json": json.dumps(report, indent=2, allow_nan=False) + "\n",
        "morning.md": morning_markdown(p),
        "preliminary.md": preliminary_markdown(p),
    }
    cut_buffer = io.StringIO()
    cut_writer = csv.DictWriter(cut_buffer, fieldnames=[
        "stage", "material", "id", "title", "quantity", "width", "height", "thickness",
        "nominal_width", "nominal_height", "status", "missing", "study_inputs",
        "margin_left", "margin_right", "margin_top", "margin_bottom", "revision", "source_sha256",
        "shape", "outline", "notch", "net_area_ft2", "opening", "cut_guide", "cut_sequence", "notes",
        "represents", "reference_thickness",
    ], extrasaction="ignore", lineterminator="\n")
    cut_writer.writeheader()
    for stage in ("drywall", "cardboard", "backing", "later", "stiffeners"):
        for row in report["cut_lists"].get(stage, []):
            export = {**row, "stage": stage, "revision": p["revision"], "source_sha256": digest(p)}
            export.update({f"margin_{edge}": value for edge, value in row.get("margins", {}).items()})
            for key in ("missing", "study_inputs"):
                export[key] = ";".join(row.get(key, []))
            for key in ("outline", "notch", "opening", "cut_guide"):
                if row.get(key) is not None:
                    export[key] = json.dumps(row[key], separators=(",", ":"))
            cut_writer.writerow({key: "TBD" if value is None else value for key, value in export.items()})
    outputs["cut-list.csv"] = cut_buffer.getvalue()
    if motion_study(p)["status"] != "unknown":
        outputs["handle-study.svg"] = motion_svg(p, digest(p))
    import hashlib

    manifest = {
        "source_sha256": digest(p),
        "revision": p["revision"],
        "artifacts": {
            name: hashlib.sha256(content.encode()).hexdigest() for name, content in outputs.items()
        },
    }
    for name, content in outputs.items():
        atomic_write(out / name, content)
    atomic_write(out / "manifest.json", json.dumps(manifest, indent=2) + "\n")
