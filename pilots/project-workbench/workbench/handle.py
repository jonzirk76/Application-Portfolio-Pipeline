"""Local planar lever-reach studies, separate from clearance-inclusive envelopes."""

import math
from html import escape


def validate_motion(p):
    motion = p["access"].get("handle_motion")
    if motion is None:
        return
    if not isinstance(motion, dict):
        raise ValueError("Handle motion must be an object")
    radius = next(
        (o for o in p.get("observations", []) if o["id"] == motion.get("radius_observation_id")),
        None,
    )
    if radius is None or radius.get("axis") != "radial_length_in_handle_rotation_plane":
        raise ValueError("Handle radius must reference a sourced radial-length observation")
    for key in ("open_clock", "closed_clock"):
        value = motion.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 12:
            raise ValueError("Handle endpoints must use integer clock positions 1 through 12")
    if motion["open_clock"] == motion["closed_clock"]:
        raise ValueError("Handle motion needs distinct open and closed positions")
    if motion.get("rotation") not in {"clockwise", "counterclockwise"}:
        raise ValueError("Handle rotation must be clockwise or counterclockwise")
    if not isinstance(motion.get("source"), str) or not motion["source"].strip():
        raise ValueError("Handle motion needs a source")


def motion_study(p):
    motion = p["access"].get("handle_motion")
    if motion is None:
        return {"status": "unknown"}
    validate_motion(p)
    observation = next(
        o for o in p["observations"] if o["id"] == motion["radius_observation_id"]
    )
    radius = observation["value"]

    def point(clock):
        angle = math.pi / 2 - clock * math.pi / 6
        return {"x": round(radius * math.cos(angle), 12), "y": round(radius * math.sin(angle), 12)}

    direction = 1 if motion["rotation"] == "clockwise" else -1
    start, end = motion["open_clock"], motion["closed_clock"]
    travel = ((end - start) * direction) % 12
    points = [{"x": 0, "y": 0}, point(start), point(end)]
    for clock in (3, 6, 9, 12):
        if ((clock - start) * direction) % 12 <= travel:
            points.append(point(clock))
    return {
        "status": "reference_study",
        "radius_in": radius,
        "radius_status": observation["status"],
        "open_clock": start,
        "closed_clock": end,
        "rotation": motion["rotation"],
        "sweep_degrees": travel * 30,
        "open_tip": point(start),
        "closed_tip": point(end),
        "relative_reach_bounds": {
            "x_min": min(pt["x"] for pt in points),
            "x_max": max(pt["x"] for pt in points),
            "y_min": min(pt["y"] for pt in points),
            "y_max": max(pt["y"] for pt in points),
        },
        "datum": "Local handle pivot; x right, y up, viewed facing wall",
        "meaning": (
            "Idealized straight radial lever reach only. No handle width/shape, hand/tool clearance, "
            "wall-plane/depth registration, obstruction survey or opening fit is inferred. "
            "These bounds are not a clearance-inclusive access envelope."
        ),
        "source": motion["source"],
        "radius_source": observation["source"],
    }


def motion_svg(p, source_hash):
    study = motion_study(p)
    if study["status"] == "unknown":
        raise ValueError("No sourced handle motion to draw")
    scale = 170 / study["radius_in"]
    pivot = (290, 310)

    def project(pt):
        return (pivot[0] + pt["x"] * scale, pivot[1] - pt["y"] * scale)

    ox, oy = project(study["open_tip"])
    cx, cy = project(study["closed_tip"])
    large = 1 if study["sweep_degrees"] > 180 else 0
    sweep = 1 if study["rotation"] == "clockwise" else 0
    arc = f"M {ox} {oy} A 170 170 0 {large} {sweep} {cx} {cy}"
    bounds = study["relative_reach_bounds"]
    bx, by = project({"x": bounds["x_min"], "y": bounds["y_max"]})
    bw = (bounds["x_max"] - bounds["x_min"]) * scale
    bh = (bounds["y_max"] - bounds["y_min"]) * scale
    labels = [
        (40, 42, "EXISTING HANDLE / LOCAL REACH STUDY", 25),
        (40, 72, f"Revision {p['revision']} · source {source_hash[:16]}", 14),
        (278, 120, "12", 16), (490, 316, "3", 16),
        (284, 512, "6", 16), (80, 316, "9", 16),
        (540, 150, f"Pivot to tip: {study['radius_in']:g} in", 22),
        (540, 194, f"Open: {study['open_clock']} o'clock", 19),
        (540, 227, f"Closed: {study['closed_clock']} o'clock", 19),
        (540, 260, f"Closing: {study['rotation']} · {study['sweep_degrees']:g} degrees", 18),
        (540, 330, f"Reach x: {bounds['x_min']:g} to {bounds['x_max']:g} in", 17),
        (540, 360, f"Reach y: {bounds['y_min']:g} to {bounds['y_max']:g} in", 17),
        (540, 410, "Shaded: idealized radial lever travel", 17),
        (540, 439, "Dashed: local reach bounds", 17),
        (40, 556, "Local origin at handle pivot · x right, y up · facing the wall", 16),
        (40, 586, "Handle width, hand/tool clearance and depth remain to establish.", 16),
        (40, 616, "Reference study only; no rough-opening size or access-fit approval inferred.", 16),
    ]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 650" role="img" aria-labelledby="title desc">',
        '<title id="title">Local handle motion study</title>',
        '<desc id="desc">Clock positions and pivot-to-tip reach; no hand clearance or opening dimensions.</desc>',
        '<rect width="1000" height="650" fill="#f5f3ec"/>',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#875319"/></marker></defs>',
        '<path d="M110 310H470 M290 130V490" stroke="#b9c4c0" stroke-width="1"/>',
        f'<path d="M {pivot[0]} {pivot[1]} L {ox} {oy} A 170 170 0 {large} {sweep} {cx} {cy} Z" fill="#f3dfb3"/>',
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" stroke="#637d8e" stroke-dasharray="6 5"/>',
        f'<path d="M{ox} {oy}L{pivot[0]} {pivot[1]}L{cx} {cy}" fill="none" stroke="#355d53" stroke-width="4"/>',
        f'<path d="{arc}" fill="none" stroke="#875319" stroke-width="3" marker-end="url(#arrow)"/>',
        f'<circle cx="{pivot[0]}" cy="{pivot[1]}" r="6" fill="#223b38"/>',
    ]
    parts.extend(
        f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="#223b38">{escape(label)}</text>'
        for x, y, label, size in labels
    )
    return "\n".join(parts) + "\n</svg>\n"
