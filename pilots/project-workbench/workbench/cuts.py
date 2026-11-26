"""Saved-design cut lists and cardboard-only tape margins; never use UI state."""

from .model import digest, number


def validate_mockup(p):
    study = p.get("mockup_study")
    if study is None:
        return
    if study.get("status") != "proposed" or not study.get("source", "").strip():
        raise ValueError("Mock-up study needs proposed status and a source")
    for key in ("opening_height", "opening_y", "cover_overlap", "tape_overlap"):
        number(study[key], f"mockup_study.{key}", positive=key == "opening_height")
    if not isinstance(study.get("include_backing", False), bool):
        raise ValueError("Mock-up include_backing must be a boolean")
    margins = study.get("tape_margins")
    if margins is not None:
        if set(margins) != {"left", "right", "top", "bottom"}:
            raise ValueError("Tape margins need left, right, top and bottom edges")
        for edge, value in margins.items():
            number(value, f"mockup_study.tape_margins.{edge}")
    height = p["measurements"]["patch_height"]["value"]
    if study["opening_y"] <= 0 or (
        height is not None and study["opening_y"] + study["opening_height"] >= height
    ):
        raise ValueError("Mock-up study needs space for upper and lower boards")


def cut_lists(p):
    result = panel_cut_lists(p)
    if p.get("mockup_study", {}).get("include_backing"):
        result["backing"] = backing_cut_rows(p)
        for row in result["backing"]:
            result["cardboard"].append({
                **row, "title": row["title"] + " template", "material": "cardboard",
                "represents": "wood", "reference_thickness": row["thickness"], "thickness": None,
            })
    return result


def backing_cut_rows(p):
    """Full-size faces derived from the saved backing study, not stock allowances."""
    design = p.get("repair_strategy", {}).get("backing_design")
    W, H = (p["measurements"][key]["value"] for key in ("patch_width", "patch_height"))
    landing = p.get("repair_strategy", {}).get("right_stud_landing", {}).get("value")
    missing = []
    for key, value in (("backing_design", design), ("patch_width", W),
                       ("patch_height", H), ("right_stud_landing", landing)):
        if value is None:
            missing.append(key)
    sizes = [(None, None), (None, None)]
    stacked = design and design.get("layout") == "stacked_field_fit"
    if stacked:
        missing = []  # Reported cuts are independent of the uncertain wall envelope.
        sizes = [(design["backer_width"], design["left_length"]),
                 (design["header_length"], design["header_height"])]
    elif not missing:
        sizes = [(design["backer_width"], H-design["pipe_top_gap"]
                  -2*design["pipe_radius"]-design["left_pipe_gap"]),
                 (W-landing, design["header_height"])]
    rows = []
    for (identifier, title), (width, height) in zip(
        (("left-backer", "Shared left backer"), ("top-header-backer", "Top header backer")), sizes
    ):
        invalid = any(value is not None and value <= 0 for value in (width, height))
        rows.append(dict(
            id=identifier, title=title, quantity=1, material="wood", shape="rectangle",
            width=None if invalid else width, height=None if invalid else height,
            nominal_width=None if invalid else width, nominal_height=None if invalid else height,
            thickness=design["backer_thickness"] if design else None,
            margins=dict.fromkeys(("left", "right", "top", "bottom"), 0),
            missing=missing, study_inputs=["backing_design"],
            status="invalid" if invalid else "unknown" if missing else design.get("cut_status", "proposed"),
            notes=("Owner-reported cut member; dry-fit/no pipe contact reported. Not screw-fastened; attachment and screw-tip paths remain unverified. Cardboard reproduces the face only."
                   if stacked else "Full-size face template / proposed wood cut. Verify actual section, pipe clearance and support fit before final wood cuts. Cardboard does not reproduce wood thickness."),
        ))
    return rows


def panel_cut_lists(p):
    """Return partial cut sizes without substituting study sizes for drywall.

    The cardboard study uses canonical measurements where present, otherwise
    sourced provisional study values. Its extra margins never change the design.
    """
    if p.get("repair_strategy", {}).get("layout") == "single_panel":
        return single_cut_lists(p)
    if p.get("repair_strategy", {}).get("layout") == "two_l_panels":
        return l_cut_lists(p)
    result = {"revision": p["revision"], "source_sha256": digest(p), "units": "in",
              "drywall": [], "cardboard": [], "later": []}
    if p.get("repair_strategy", {}).get("layout") != "top_bottom_deferred_sides":
        result["reason"] = "Cut lists need the upper/lower staged repair strategy."
        return result
    measurements = p["measurements"]
    study = p.get("mockup_study", {})
    landing = p.get("repair_strategy", {}).get("right_stud_landing", {}).get("value", 0)
    flush_right = p["repair_strategy"].get("cover_right_edge") == "repair_boundary"

    def rows(cardboard=False):
        values, fallback = {}, []
        for key in ("patch_width", "patch_height", "opening_y", "opening_height", "cover_overlap"):
            values[key] = measurements[key]["value"]
            if cardboard and values[key] is None and key in study:
                values[key] = study[key]
                fallback.append(key)
        W, H, y, h, o = (values[k] for k in values)
        bad_layout = y is not None and (y <= 0 or (None not in (H, h) and y + h >= H))
        upper = None if None in (H, y, h) else H - y - h
        dimensions = [
            ("repair-bottom", "Lower repair panel", W, y, ["patch_width", "opening_y"]),
            ("repair-top", "Upper repair panel", W, upper,
             ["patch_width", "patch_height", "opening_y", "opening_height"]),
            ("temporary-cover", "Temporary cover",
             None if None in (W, o) else W + o if flush_right else W - landing + 2 * o,
             None if None in (h, o) else h + 2 * o,
             ["patch_width", "opening_height", "cover_overlap"]),
        ]
        output = []
        for identifier, title, width, height, dependencies in dimensions:
            allowance = study.get("tape_overlap") if cardboard else 0
            margins = {"left": 0, "right": 0, "top": 0, "bottom": 0}
            if cardboard and identifier != "temporary-cover":
                edge_allowances = study.get("tape_margins", dict.fromkeys(margins, allowance))
                for edge in ("left", "right", "bottom" if identifier == "repair-bottom" else "top"):
                    margins[edge] = edge_allowances[edge]
            missing = [key for key in dependencies if values[key] is None]
            if cardboard and identifier != "temporary-cover" and any(v is None for v in margins.values()):
                missing.append("tape_overlap")
            invalid = bad_layout or any(v is not None and v <= 0 for v in (width, height))
            if invalid:
                width = height = None
            cut_width = None if width is None or None in (margins["left"], margins["right"]) else width + margins["left"] + margins["right"]
            cut_height = None if height is None or None in (margins["top"], margins["bottom"]) else height + margins["top"] + margins["bottom"]
            proposed = cardboard or any(measurements[key]["status"] != "measured" for key in dependencies)
            if identifier == "temporary-cover" and landing:
                proposed |= p["repair_strategy"]["right_stud_landing"]["status"] != "measured"
            output.append({
                "id": identifier, "title": title, "quantity": 1,
                "material": "cardboard" if cardboard else "drywall",
                "width": cut_width, "height": cut_height,
                "nominal_width": width, "nominal_height": height,
                "thickness": None if cardboard else measurements["drywall_thickness"]["value"],
                "margins": margins, "missing": missing,
                "study_inputs": [key for key in dependencies if key in fallback],
                "status": "invalid" if invalid else "unknown" if missing else "proposed" if proposed else "measured",
            })
        return output

    result["drywall"] = rows()
    result["cardboard"] = rows(True)
    W = measurements["patch_width"]["value"]
    x, w, h = (measurements[k]["value"] for k in ("opening_x", "opening_width", "opening_height"))
    for identifier, title, width in (
        ("infill-left", "Left side infill", x),
        ("infill-right", "Right side infill", None if None in (W, x, w) else W - x - w),
    ):
        deferred = p["repair_strategy"].get("defer_side_infill_dimensions", False)
        if deferred:
            width = None
        invalid = width is not None and width < 0
        result["later"].append({"id": identifier, "title": title, "quantity": 1,
                                "width": None if invalid else width, "height": None if deferred else h, "material": "drywall",
                                "notes": "Future opening, side backing and infill cuts await permanent access design." if deferred else "",
                                "missing": ["permanent_access_design"] if deferred else [],
                                "status": "invalid" if invalid else "unknown" if None in (width, h) else "proposed"})
        if width == 0:
            result["later"][-1].update(quantity=0, status="not_required")
    return result


def l_cut_lists(p):
    from .panels import l_panels, panel_stiffeners

    result = dict(revision=p["revision"], source_sha256=digest(p), units="in",
                  drywall=[], cardboard=[], later=[])
    measurements, study = p["measurements"], p.get("mockup_study", {})
    keys = ("patch_width", "patch_height", "opening_x", "opening_y", "opening_width", "opening_height")
    for stage in ("drywall", "cardboard"):
        values = {key: measurements[key]["value"] for key in keys}
        fallback = []
        if stage == "cardboard":
            for key in ("opening_x", "opening_y"):
                if values[key] is None and study.get(key) is not None:
                    values[key] = study[key]
                    fallback.append(key)
        missing = [key for key in keys if values[key] is None]
        W, H, x, y, w, h = (values[key] for key in keys)
        panels, invalid = [], False
        if not missing:
            try:
                panels = l_panels(W, H, x, y, w, h)
                landing = p.get("repair_strategy", {}).get("right_stud_landing", {}).get("value", 0)
                if x+w > W-landing:
                    raise ValueError("Opening enters the right stud landing")
            except ValueError:
                invalid = True
                panels = []
        for i, (identifier, title) in enumerate((("repair-bottom", "Lower-left L panel"),
                                                ("repair-top", "Upper-right L panel"))):
            row = dict(id=identifier, title=title, quantity=1, shape="L",
                       material=stage if stage == "cardboard" else "drywall",
                       width=W, height=None, nominal_width=W, nominal_height=None,
                       thickness=None if stage == "cardboard" else measurements["drywall_thickness"]["value"],
                       missing=missing, study_inputs=fallback, outline=None, nominal_outline=None,
                       margins=dict.fromkeys(("left", "right", "top", "bottom"), 0),
                       status="invalid" if invalid else "unknown" if missing else "proposed")
            if panels:
                panel = panels[i]
                margins = row["margins"]
                if stage == "cardboard":
                    allowed = study.get("tape_margins", dict.fromkeys(margins, study.get("tape_overlap", 0)))
                    for edge in ("left", "right", "bottom" if i == 0 else "top"):
                        margins[edge] = allowed[edge]
                pts = panel["points"]
                expanded = [[px - margins["left"] if px == 0 else px + margins["right"] if px == W else px,
                             py - margins["bottom"] if py == 0 else py + margins["top"] if py == H else py]
                            for px, py in pts]
                minx, miny = min(pt[0] for pt in expanded), min(pt[1] for pt in expanded)
                row.update(width=W+margins["left"]+margins["right"],
                           height=panel["height"]+margins["bottom"]+margins["top"],
                           nominal_height=panel["height"],
                           outline=[[px-minx, py-miny] for px, py in expanded],
                           nominal_outline=[[px-minx, py-miny] for px, py in pts],
                           net_area_ft2=panel["area_in2"]/144,
                           notch=dict(corner="upper_right" if i == 0 else "lower_left",
                                      width=W-x if i == 0 else x+w, height=h))
            if invalid:
                row.update(width=None, nominal_width=None)
            result[stage].append(row)
        overlap = measurements["cover_overlap"]["value"]
        cover_missing = [key for key in ("opening_width", "opening_height", "cover_overlap")
                         if measurements[key]["value"] is None]
        result[stage].append(dict(id="temporary-cover", title="Access cover — design TBD", quantity=1,
                                 shape="rectangle", material=stage if stage == "cardboard" else "drywall",
                                 width=None if w is None or overlap is None else w+2*overlap,
                                 height=None if h is None or overlap is None else h+2*overlap,
                                 nominal_width=None if w is None or overlap is None else w+2*overlap,
                                 nominal_height=None if h is None or overlap is None else h+2*overlap,
                                 thickness=None if stage == "cardboard" else measurements["drywall_thickness"]["value"],
                                 margins=dict.fromkeys(("left", "right", "top", "bottom"), 0),
                                 missing=cover_missing, study_inputs=[],
                                 status="unknown" if cover_missing else "proposed"))
    stiffeners = panel_stiffeners(p)
    result["stiffeners"] = []
    if p["repair_strategy"].get("panel_stiffeners"):
        for i, title in enumerate(("Lower panel stiffener", "Upper panel stiffener")):
            piece = stiffeners["pieces"][i] if stiffeners["pieces"] else {}
            result["stiffeners"].append(dict(
                id=piece.get("id", "lower-panel-stiffener" if i == 0 else "upper-panel-stiffener"),
                title=title, quantity=1, shape="rectangle", material="plywood_candidate",
                width=piece.get("width"), height=piece.get("height"), thickness=piece.get("depth"),
                status=stiffeners["status"], missing=stiffeners.get("missing", []),
                notes="Provisional rib; attachment, stock and crack performance unverified. Vertical buffer only.",
            ))
    return result


def single_cut_lists(p):
    """One intact drywall blank; cardboard cuts the final opening for a fit trial.

    Share the small-opening validation, cover and rib rows with the two-L study.
    The internal drywall lines are marks, never pre-installation cut contours.
    """
    result = l_cut_lists(p)
    m = p["measurements"]
    allowance = p["repair_strategy"]["access_cutting"]["finish_allowance_per_edge"]
    W, H = (m[k]["value"] for k in ("patch_width", "patch_height"))
    for stage in ("drywall", "cardboard"):
        old = result[stage][0]
        row = {**old, "id": "repair-panel", "title": "Single repair panel" if stage == "drywall" else "Full-panel fit template",
               "shape": "rectangle", "finished_shape": "rectangle_with_opening",
               "nominal_width": W, "nominal_height": H, "notch": None,
               "outline": None, "nominal_outline": None, "opening": None, "cut_guide": None}
        margins = row["margins"]
        if stage == "cardboard":
            allowed = p.get("mockup_study", {}).get("tape_margins", {})
            for edge in margins:
                margins[edge] = allowed.get(edge, p.get("mockup_study", {}).get("tape_overlap", 0))
        row["width"] = None if W is None else W+margins["left"]+margins["right"]
        row["height"] = None if H is None else H+margins["top"]+margins["bottom"]
        if old["status"] not in {"unknown", "invalid"}:
            x, y = (m[k]["value"] for k in ("opening_x", "opening_y"))
            if stage == "cardboard":
                x = x if x is not None else p["mockup_study"]["opening_x"]
                y = y if y is not None else p["mockup_study"]["opening_y"]
            w, h = (m[k]["value"] for k in ("opening_width", "opening_height"))
            row["nominal_outline"] = [[margins["left"], margins["bottom"]],
                                      [margins["left"]+W, margins["bottom"]],
                                      [margins["left"]+W, margins["bottom"]+H],
                                      [margins["left"], margins["bottom"]+H]]
            row["outline"] = [[0, 0], [row["width"], 0],
                              [row["width"], row["height"]], [0, row["height"]]]
            row["opening"] = dict(x=x+margins["left"], y=y+margins["bottom"], width=w, height=h,
                                  action="cut_template" if stage == "cardboard" else "mark_only_before_attachment")
            row["cut_guide"] = None if stage == "cardboard" else dict(
                x=x+allowance, y=y+allowance, width=w-2*allowance, height=h-2*allowance,
                allowance_per_edge=allowance, action="cut_after_attachment")
            row["net_area_ft2"] = (W*H-w*h)/144
        row["cut_sequence"] = "cut_template_before_trial" if stage == "cardboard" else "attach_intact_then_cut_access"
        row["notes"] = ("Cut the finished-size opening for valve/grip fit; separately test intact-panel clearance."
                        if stage == "cardboard" else
                        "Internal lines are layout marks only before attachment. Verify valve clearance and protected tool paths; remove waste without levering against the retained board or plumbing. Alternative: floor-cut with a temporary cover brace; attachment and bracing effectiveness TBD.")
        result[stage] = [row, result[stage][-1]]
    return result
