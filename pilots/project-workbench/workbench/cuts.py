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
    height = p["measurements"]["patch_height"]["value"]
    if study["opening_y"] <= 0 or (
        height is not None and study["opening_y"] + study["opening_height"] >= height
    ):
        raise ValueError("Mock-up study needs space for upper and lower boards")


def cut_lists(p):
    """Return partial cut sizes without substituting study sizes for drywall.

    The cardboard study uses canonical measurements where present, otherwise
    sourced provisional study values. Its extra margins never change the design.
    """
    result = {"revision": p["revision"], "source_sha256": digest(p), "units": "in",
              "drywall": [], "cardboard": [], "later": []}
    if p.get("repair_strategy", {}).get("layout") != "top_bottom_deferred_sides":
        result["reason"] = "Cut lists need the upper/lower staged repair strategy."
        return result
    measurements = p["measurements"]
    study = p.get("mockup_study", {})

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
             None if None in (W, o) else W + 2 * o,
             None if None in (h, o) else h + 2 * o,
             ["patch_width", "opening_height", "cover_overlap"]),
        ]
        output = []
        for identifier, title, width, height, dependencies in dimensions:
            allowance = study.get("tape_overlap") if cardboard else 0
            margins = {"left": 0, "right": 0, "top": 0, "bottom": 0}
            if cardboard and identifier != "temporary-cover":
                margins.update(left=allowance, right=allowance)
                margins["bottom" if identifier == "repair-bottom" else "top"] = allowance
            missing = [key for key in dependencies if values[key] is None]
            if cardboard and allowance is None:
                missing.append("tape_overlap")
            invalid = bad_layout or any(v is not None and v <= 0 for v in (width, height))
            if invalid:
                width = height = None
            cut_width = None if width is None or None in (margins["left"], margins["right"]) else width + margins["left"] + margins["right"]
            cut_height = None if height is None or None in (margins["top"], margins["bottom"]) else height + margins["top"] + margins["bottom"]
            proposed = cardboard or any(measurements[key]["status"] != "measured" for key in dependencies)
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
        invalid = width is not None and width < 0
        result["later"].append({"id": identifier, "title": title, "quantity": 1,
                                "width": None if invalid else width, "height": h, "material": "drywall",
                                "status": "invalid" if invalid else "unknown" if None in (width, h) else "proposed"})
        if width == 0:
            result["later"][-1].update(quantity=0, status="not_required")
    return result
