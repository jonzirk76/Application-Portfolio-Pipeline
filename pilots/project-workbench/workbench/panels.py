"""Repair panel profiles and provisional reinforcing ribs."""


def single_panel(width, height, x, y, opening_width, opening_height):
    if not (0 < x < x + opening_width < width and
            0 < y < y + opening_height < height):
        raise ValueError("Single panel needs material on all four sides of the opening")
    return [dict(id="repair-panel", title="Single repair panel", x=0, y=0,
                 width=width, height=height, shape="rectangle_with_opening",
                 points=[[0, 0], [width, 0], [width, height], [0, height]],
                 holes=[[[x, y], [x, y+opening_height],
                         [x+opening_width, y+opening_height], [x+opening_width, y]]],
                 area_in2=width*height-opening_width*opening_height)]


def polygon_area(points):
    return abs(sum(a[0] * b[1] - b[0] * a[1]
                   for a, b in zip(points, points[1:] + points[:1]))) / 2


def l_panels(width, height, x, y, opening_width, opening_height):
    if not (0 < x < x + opening_width < width and
            0 < y < y + opening_height < height):
        raise ValueError("Two L-shaped boards need material on all four sides of the opening")
    right, top = x + opening_width, y + opening_height
    outlines = [
        ("repair-bottom", "Lower-left L panel", 0, top,
         [[0, 0], [width, 0], [width, y], [x, y], [x, top], [0, top]]),
        ("repair-top", "Upper-right L panel", y, height - y,
         [[0, top], [right, top], [right, y], [width, y], [width, height], [0, height]]),
    ]
    return [dict(id=id, title=title, x=0, y=bottom, width=width, height=blank_height,
                 shape="L", points=points, area_in2=polygon_area(points))
            for id, title, bottom, blank_height, points in outlines]


def panel_stiffeners(p):
    """Candidate horizontal ribs; attachment/strength are unverified."""
    strategy = p.get("repair_strategy", {})
    d, backing = strategy.get("panel_stiffeners"), strategy.get("backing_design")
    if d is None:
        return {"status": "not_required", "pieces": [], "missing": []}
    m = p["measurements"]
    keys = ("patch_width", "patch_height", "opening_y", "opening_height", "drywall_thickness")
    missing = [key for key in keys if m[key]["value"] is None]
    if backing is None:
        missing.append("backing_design")
    landing = strategy.get("right_stud_landing")
    if landing is None:
        missing.append("right_stud_landing")
    if missing:
        return {"status": "unknown", "pieces": [], "missing": missing}
    W, H, y, h, T = (m[key]["value"] for key in keys)
    x = backing["backer_width"]/2 + d["perimeter_gap"]
    length = W-landing["value"]-d["perimeter_gap"]-x
    lower_y = y-d["setback"]-d["strip_width"]
    upper_y = y+h+d["setback"]
    header_bottom = H-backing["pipe_top_gap"]+backing["header_pipe_gap"]
    clearance = (-T-d["thickness"]) - (backing["pipe_center_z"]+backing["pipe_radius"])
    if length <= 0 or lower_y < 0 or upper_y+d["strip_width"] > min(H, header_bottom):
        return {"status": "invalid", "pieces": [], "missing": [],
                "reason": "Stiffeners do not fit between perimeter supports and opening buffers"}
    if clearance <= 0:
        return {"status": "invalid", "pieces": [], "missing": [],
                "reason": "Stiffener depth touches or overlaps the modeled riser"}
    single = strategy.get("layout") == "single_panel"
    return {"status": "proposed", "missing": [], "vertical_cut_buffer": d["setback"],
            "modeled_riser_clearance": clearance, "attachment": d["attachment"],
            "pieces": [dict(id=id, panel_id=panel, title=title, x=x, y=bottom,
                            z=-T-d["thickness"], width=length, height=d["strip_width"],
                            depth=d["thickness"])
                       for id, panel, title, bottom in (
                           ("lower-panel-stiffener", "repair-panel" if single else "repair-bottom", "Lower panel stiffener", lower_y),
                           ("upper-panel-stiffener", "repair-panel" if single else "repair-top", "Upper panel stiffener", upper_y))]}
