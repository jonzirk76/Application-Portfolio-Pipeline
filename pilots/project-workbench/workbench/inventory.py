"""Evidence-backed equipment inventory, separate from exact BOM stock counts."""

import csv
import io


def validate_inventory(p):
    items = p.get("inventory", [])
    ids = set()
    for item in items:
        if not item["id"] or item["id"] in ids:
            raise ValueError("Inventory IDs must be unique and nonempty")
        ids.add(item["id"])
        if item["status"] not in {"confirmed", "pending", "not_owned", "unknown"}:
            raise ValueError("Invalid inventory status")
        if not item["title"].strip() or not item["unit"].strip():
            raise ValueError("Inventory needs title and unit")
        minimum, exact = item["minimum_quantity"], item["exact_quantity"]
        for value in (minimum, exact):
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, int) or value < 0
            ):
                raise ValueError("Inventory quantities must be nonnegative integers or unknown")
        if exact is not None and (minimum is None or exact < minimum):
            raise ValueError("Exact inventory count cannot be below its minimum")
        if item["status"] == "confirmed" and (minimum is None or minimum < 1):
            raise ValueError("Confirmed inventory needs a positive minimum")
        if item["status"] == "not_owned" and (minimum != 0 or exact != 0):
            raise ValueError("Not-owned inventory needs explicit zero counts")
        if item["status"] == "unknown" and (minimum is not None or exact is not None):
            raise ValueError("Unknown inventory must not imply a counted absence")
        if not item["evidence"]:
            raise ValueError("Inventory needs evidence, including the source of an unknown")
        for evidence in item["evidence"]:
            if evidence["kind"] not in {"owner_report", "purchase", "field_use", "not_audited"}:
                raise ValueError("Invalid inventory evidence kind")
            if not evidence["source"].strip():
                raise ValueError("Inventory evidence needs a source")
    for line in p["bom"]:
        for link in line.get("inventory_links", []):
            if link["inventory_id"] not in ids or not link["note"].strip():
                raise ValueError("BOM inventory link needs an existing item and assessment")


def inventory_review(p, line):
    """Availability and specification evidence never silently replace exact counts."""
    by_id = {item["id"]: item for item in p.get("inventory", [])}
    return "; ".join(
        f"{by_id[link['inventory_id']]['status'].upper()}: "
        f"{by_id[link['inventory_id']]['title']} — {link['note']}"
        for link in line.get("inventory_links", [])
    )


def inventory_artifacts(p):
    def safe(value):
        value = str(value).replace("\n", " ")
        return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value

    lines = [
        "# Equipment inventory", "", f"Project revision {p['revision']}", "",
        "CONFIRMED = owner-reported available; PENDING = planned acquisition; "
        "NOT_OWNED = explicitly absent; UNKNOWN = not audited. Purchase and field-use "
        "evidence are recorded separately. Quantities are minimums unless explicitly counted. "
        "No receipts or paid prices were supplied.", "",
        "Inventory is reusable equipment knowledge; BOM specification fit and exact stock "
        "accounting remain separate. UNKNOWN does not create a purchase requirement.", "",
        "| Item | Status | Minimum / exact | Evidence | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    buffer = io.StringIO()
    fields = ["id", "title", "status", "minimum_quantity", "exact_quantity", "unit",
              "capabilities", "evidence", "notes"]
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for item in p.get("inventory", []):
        evidence = "; ".join(f"{e['kind']}: {e['source']}" for e in item["evidence"])
        quantities = ["TBD" if item[key] is None else str(item[key])
                      for key in ("minimum_quantity", "exact_quantity")]
        row = [item["title"], item["status"].upper(),
               " / ".join(quantities) + " " + item["unit"], evidence, item["notes"]]
        lines.append("| " + " | ".join(v.replace("|", "\\|") for v in row) + " |")
        export = {key: item[key] for key in fields if key not in {"capabilities", "evidence"}}
        export.update(capabilities="; ".join(item["capabilities"]), evidence=evidence)
        writer.writerow({k: safe("TBD" if v is None else v) for k, v in export.items()})
    return {"inventory.md": "\n".join(lines) + "\n", "inventory.csv": buffer.getvalue()}
