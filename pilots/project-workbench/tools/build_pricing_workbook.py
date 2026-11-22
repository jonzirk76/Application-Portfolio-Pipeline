"""Build an offline, source-linked shopping workbook from recorded quote facts.

Optional build dependency: XlsxWriter 3.3.1. No network requests or purchases.
"""

import argparse
import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import xlsxwriter
from xlsxwriter.utility import xl_col_to_name

RETAILERS = ("Home Depot", "Lowe's", "Ace Hardware")
HOSTS = dict(zip(RETAILERS, ("www.homedepot.com", "www.lowes.com", "www.acehardware.com")))
ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "projects/garage-wall/pricing/online-quotes.json"


def validate(data, project):
    expected = hashlib.sha256(json.dumps(project, sort_keys=True, allow_nan=False).encode()).hexdigest()
    if data["project_source_sha256"] != expected or data["project_revision"] != project["revision"]:
        raise ValueError("Quote snapshot does not match its associated project revision")
    items = {item["id"]: item for item in data["items"]}
    bom_ids = {b["id"] for b in project["bom"]}
    if len(items) != len(data["items"]):
        raise ValueError("Duplicate comparison item")
    for item in items.values():
        if item["bom_id"] not in bom_ids or item["include"] not in (0, 1):
            raise ValueError("Invalid BOM link or include flag")
        if not math.isfinite(item["target"]) or item["target"] < 0:
            raise ValueError("Invalid budget target")
    pairs, ids = set(), set()
    for offer in data["offers"]:
        key = (offer["item_id"], offer["retailer"])
        if key in pairs or offer["quote_id"] in ids or key[0] not in items or key[1] not in RETAILERS:
            raise ValueError("Duplicate or invalid quote identity")
        pairs.add(key)
        ids.add(offer["quote_id"])
        price = offer["package_price_usd"]
        if price is not None:
            if not math.isfinite(price) or price <= 0 or not offer["coverage_units"] or offer["coverage_units"] <= 0:
                raise ValueError("Priced offers need a positive price and package coverage")
            if not offer["url"] or urlparse(offer["url"]).hostname != HOSTS[offer["retailer"]]:
                raise ValueError("Priced offers need a direct retailer source URL")
    if pairs != {(i, r) for i in items for r in RETAILERS}:
        raise ValueError("Each comparison item needs a priced or explicitly unresolved slot per retailer")


def money(value):
    return round(value + 1e-9, 2)


def build(path=DEFAULT, out=None):
    path = Path(path)
    out = Path(out) if out else path.with_name("controlled-demolition-pricing.xlsx")
    data = json.loads(path.read_text())
    project_path = path.parent.parent / "project.json"
    project = json.loads(project_path.read_text())
    validate(data, project)
    items, offers = data["items"], data["offers"]
    by_pair = {(o["item_id"], o["retailer"]): (i + 2, o) for i, o in enumerate(offers)}
    item_by_id = {item["id"]: item for item in items}
    caches = []
    for item in items:
        need = item["target"] if item["include"] else 0
        values = []
        for retailer in RETAILERS:
            offer = by_pair[item["id"], retailer][1]
            price = offer["package_price_usd"]
            packs = 0 if not need else ("" if price is None else math.ceil(need / offer["coverage_units"]))
            cost = 0 if not need else ("" if packs == "" else money(packs * price))
            if need and item["id"] == "vacuum":
                packs = cost = ""  # Default acquisition is Borrow/Rent, not purchase.
            values.append((packs, cost))
        candidates = [(cost, i) for i, (_, cost) in enumerate(values) if isinstance(cost, (int, float))]
        selected = min(candidates)[0] if candidates else ""
        chosen = "Excluded" if not item["include"] else (
            "Acquisition quote needed" if item["id"] == "vacuum" and need else
            RETAILERS[min(candidates)[1]] if candidates else "Unpriced"
        )
        caches.append({"need": need, "values": values, "selected": selected, "chosen": chosen})

    out.parent.mkdir(parents=True, exist_ok=True)
    book = xlsxwriter.Workbook(str(out), {"strings_to_formulas": False, "strings_to_urls": False})
    book.set_properties({"title": "Garage controlled-cleanup price comparison", "author": "Project Workbench",
                         "comments": "Provisional online prices; no local inventory or purchase implied.",
                         "created": datetime.fromisoformat(data["retrieved_on"] + "T00:00:00")})
    book.set_calc_mode("auto")
    palette = {"green": "#254D45", "light": "#EFF4EF", "gold": "#F5E5BE", "blue": "#E7F1FF", "gray": "#F0F0F0"}
    title = book.add_format({"bold": True, "font_size": 20, "font_color": palette["green"]})
    head = book.add_format({"bold": True, "font_color": "white", "bg_color": palette["green"], "text_wrap": True, "valign": "vcenter"})
    text = book.add_format({"font_size": 10, "valign": "top", "text_wrap": True})
    num = book.add_format({"font_size": 10, "valign": "top", "num_format": "0.##"})
    usd = book.add_format({"font_size": 10, "valign": "top", "num_format": "$#,##0.00"})
    entry = book.add_format({"font_size": 10, "valign": "top", "bg_color": palette["blue"], "num_format": "0.##", "text_wrap": True})
    warning = book.add_format({"font_size": 10, "valign": "top", "bg_color": palette["gold"], "text_wrap": True})
    sub = book.add_format({"bold": True, "font_color": palette["green"], "font_size": 12})
    link = book.add_format({"font_size": 10, "font_color": "#186DB0", "underline": 1, "text_wrap": True})
    start, shopping, buy, quotes, bom = [book.add_worksheet(n) for n in ("Start here", "Compare", "Buy list", "Offers", "BOM snapshot")]
    for sheet in (start, shopping, buy, quotes, bom):
        sheet.hide_gridlines(2)
        sheet.set_tab_color(palette["green"])
        sheet.set_landscape()
        sheet.set_paper(9)
        sheet.fit_to_pages(1, 0)
        sheet.set_footer("&LProvisional / 2026-11-19 / 08854&RPage &P of &N")

    q_headers = ["Quote ID", "Item ID", "Retailer", "Candidate product", "Model / SKU", "Package", "Units per package", "Package price USD", "Budget unit", "Price per budget unit", "Retrieved on", "Retailer source URL", "Evidence basis", "Crawl note", "Seller", "Local price / stock", "Match basis", "Notes", "Recorded price evidence"]
    quotes.write_row(0, 0, q_headers, head)
    for r, offer in enumerate(offers, 1):
        item = item_by_id[offer["item_id"]]
        fields = [offer["quote_id"], offer["item_id"], offer["retailer"], offer["product"], offer["model"], offer["package_description"], offer["coverage_units"], offer["package_price_usd"], item["unit"]]
        for c, value in enumerate(fields):
            if value is None:
                quotes.write_blank(r, c, None, warning if c in (6, 7) else text)
            else:
                quotes.write(r, c, value, usd if c == 7 else num if c == 6 else text)
        n = r + 1
        price = offer["package_price_usd"]
        quotes.write_formula(r, 9, f'=IF(AND(ISNUMBER(H{n}),ISNUMBER(G{n}),G{n}>0),H{n}/G{n},"")', usd,
                             "" if price is None else price / offer["coverage_units"])
        quotes.write(r, 10, offer["retrieved_on"], text)
        if offer["url"]:
            quotes.write_url(r, 11, offer["url"], link, offer["url"])
        else:
            quotes.write(r, 11, "No compatible priced source verified", warning)
        tail = [offer[k] for k in ("price_basis", "crawl_note", "seller", "location_status", "match", "notes", "evidence")]
        quotes.write_row(r, 12, tail, text)
        quotes.set_row(r, 58)
    quotes.autofilter(0, 0, len(offers), len(q_headers) - 1)
    quotes.freeze_panes(1, 4)
    quotes.set_row(0, 35)
    quotes.set_column("A:C", 15)
    quotes.set_column("D:F", 29)
    quotes.set_column("G:K", 15)
    quotes.set_column("L:L", 46)
    quotes.set_column("M:S", 30)

    shopping.merge_range("A1:X2", "Controlled-cleanup kit / compare whole-package costs", title)
    shopping.merge_range("A3:X3", "BLUE cells are editable. Empty Have = zero ONLY in this provisional estimate; ownership is still unverified. Amounts are pre-tax, shipping excluded.", warning)
    shopping.merge_range("A4:X4", "Include=1 puts an item in this scenario. Conditional PPE, vacuum purchase, wardrobe, scrap and optional tools start excluded. Borrow/Rent requires a separate quote.", text)
    headers = ["Group", "Item", "Include 1/0", "Target units", "Unit", "Have units", "Need units", "Acquisition", "HD package", "HD price", "HD packs", "HD subtotal", "Lowe's package", "Lowe's price", "Lowe's packs", "Lowe's subtotal", "Ace package", "Ace price", "Ace packs", "Ace subtotal", "Choose retailer", "Selected subtotal", "Chosen retailer / status", "Basis / cautions"]
    shopping.write_row(5, 0, headers, head)
    for i, (item, cache) in enumerate(zip(items, caches)):
        r, n = i + 6, i + 7
        shopping.write(r, 0, item["group"], text)
        shopping.write(r, 1, item["title"], text)
        shopping.write(r, 2, item["include"], entry)
        shopping.write(r, 3, item["target"], entry)
        shopping.write(r, 4, item["unit"], text)
        shopping.write_blank(r, 5, None, entry)
        shopping.write_formula(r, 6, f'=IF(OR(C{n}=0,H{n}="Skip"),0,MAX(0,D{n}-IF(F{n}="",0,F{n})))', num, cache["need"])
        shopping.write(r, 7, "Borrow/Rent" if item["id"] == "vacuum" else "Buy if missing", entry)
        cost_refs = []
        for j, retailer in enumerate(RETAILERS):
            qrow, offer = by_pair[item["id"], retailer]
            c = 8 + j * 4
            price_col, packs_col, cost_col = (xl_col_to_name(c + k) for k in (1, 2, 3))
            cost_refs.append(cost_col + str(n))
            shopping.write_formula(r, c, f"=Offers!F{qrow}", text, offer["package_description"])
            shopping.write_formula(r, c + 1, f'=IF(ISNUMBER(Offers!H{qrow}),Offers!H{qrow},"")', usd,
                                   "" if offer["package_price_usd"] is None else offer["package_price_usd"])
            shopping.write_comment(r, c + 1, f"{offer['quote_id']}: {offer['url'] or 'No compatible priced offer'}\n{offer['price_basis']}\n{offer['notes']}")
            shopping.write_formula(r, c + 2, f'=IF(G{n}=0,0,IF(H{n}="Borrow/Rent","",IF(ISNUMBER({price_col}{n}),ROUNDUP(G{n}/Offers!G{qrow},0),"")))', num, cache["values"][j][0])
            shopping.write_formula(r, c + 3, f'=IF(G{n}=0,0,IF(AND(ISNUMBER({price_col}{n}),ISNUMBER({packs_col}{n})),ROUND({price_col}{n}*{packs_col}{n},2),""))', usd, cache["values"][j][1])
        refs = ",".join(cost_refs)
        shopping.write(r, 20, "Lowest listed", entry)
        shopping.write_formula(r, 21,
            f'=IF(G{n}=0,0,IF(H{n}="Borrow/Rent","",IF(U{n}="Lowest listed",IF(COUNT({refs})=0,"",MIN({refs})),IF(U{n}="Home Depot",L{n},IF(U{n}="Lowe\'s",P{n},T{n})))))', usd, cache["selected"])
        shopping.write_formula(r, 22,
            f'=IF(C{n}=0,"Excluded",IF(H{n}="Skip","Skipped",IF(G{n}=0,"No units needed",IF(H{n}="Borrow/Rent","Acquisition quote needed",IF(V{n}="","Unpriced",IF(U{n}<>"Lowest listed",U{n},IF(L{n}=V{n},"Home Depot",IF(P{n}=V{n},"Lowe\'s","Ace Hardware"))))))))', text, cache["chosen"])
        shopping.write(r, 23, item["note"], text)
        shopping.set_row(r, 54)
    last = len(items) + 6
    shopping.freeze_panes(6, 2)
    shopping.autofilter(5, 0, last - 1, 23)
    shopping.set_row(5, 38)
    shopping.set_column("A:A", 20)
    shopping.set_column("B:B", 32)
    shopping.set_column("C:G", 12)
    shopping.set_column("H:H", 18)
    for c in (8, 12, 16):
        shopping.set_column(c, c, 28)
        shopping.set_column(c + 1, c + 3, 13)
    shopping.set_column("U:W", 22)
    shopping.set_column("X:X", 55)
    shopping.data_validation(6, 2, last - 1, 2, {"validate": "integer", "criteria": "between", "minimum": 0, "maximum": 1})
    for c in (3, 5):
        shopping.data_validation(6, c, last - 1, c, {"validate": "decimal", "criteria": ">=", "value": 0})
    shopping.data_validation(6, 7, last - 1, 7, {"validate": "list", "source": ["Buy if missing", "Borrow/Rent", "Skip"]})
    shopping.data_validation(6, 20, last - 1, 20, {"validate": "list", "source": ["Lowest listed", *RETAILERS]})
    shopping.conditional_format(6, 21, last - 1, 21, {"type": "cell", "criteria": ">", "value": 0,
        "format": book.add_format({"bg_color": palette["light"], "num_format": "$#,##0.00"})})

    buy.merge_range("A1:J2", "Buy / borrow list — provisional until inventory is checked", title)
    buy.merge_range("A3:J3", "Edit BLUE cells on Compare, then filter this list by retailer/status. Excluded, owned and unresolved acquisition items remain visible.", warning)
    buy.write_row(5, 0, ["Item", "Need", "Unit", "Retailer / status", "Candidate product", "Packages", "Package price", "Line subtotal", "Quote ID", "Retailer page"], head)
    for i, (item, cache) in enumerate(zip(items, caches)):
        r, n = i + 6, i + 7
        buy.write_formula(r, 0, f"=Compare!B{n}", text, item["title"])
        buy.write_formula(r, 1, f"=Compare!G{n}", num, cache["need"])
        buy.write_formula(r, 2, f"=Compare!E{n}", text, item["unit"])
        buy.write_formula(r, 3, f"=Compare!W{n}", text, cache["chosen"])
        chosen_index = RETAILERS.index(cache["chosen"]) if cache["chosen"] in RETAILERS else None
        for col, qcol in ((4, "D"), (6, "H"), (8, "A")):
            source_cells = [f"Offers!{qcol}{by_pair[item['id'], ret][0]}" for ret in RETAILERS]
            formula = f'=IF(D{n}="Home Depot",{source_cells[0]},IF(D{n}="Lowe\'s",{source_cells[1]},IF(D{n}="Ace Hardware",{source_cells[2]},"")))'
            value = ""
            if chosen_index is not None:
                offer = by_pair[item["id"], RETAILERS[chosen_index]][1]
                value = offer[{4: "product", 6: "package_price_usd", 8: "quote_id"}[col]] or ""
            buy.write_formula(r, col, formula, usd if col == 6 else text, value)
        urls = [f"Offers!L{by_pair[item['id'], ret][0]}" for ret in RETAILERS]
        buy.write_formula(r, 9,
            f'=IF(OR(D{n}="Home Depot",D{n}="Lowe\'s",D{n}="Ace Hardware"),HYPERLINK(IF(D{n}="Home Depot",{urls[0]},IF(D{n}="Lowe\'s",{urls[1]},{urls[2]})),"Open retailer listing"),"")',
            link, "Open retailer listing" if chosen_index is not None else "")
        buy.write_formula(r, 5, f'=IF(D{n}="Home Depot",Compare!K{n},IF(D{n}="Lowe\'s",Compare!O{n},IF(D{n}="Ace Hardware",Compare!S{n},"")))', num,
                          "" if chosen_index is None else cache["values"][chosen_index][0])
        buy.write_formula(r, 7, f"=Compare!V{n}", usd, cache["selected"])
        buy.set_row(r, 43)
    buy.autofilter(5, 0, last - 1, 9)
    buy.freeze_panes(6, 1)
    buy.set_column("A:A", 34)
    buy.set_column("B:C", 11)
    buy.set_column("D:E", 30)
    buy.set_column("F:I", 14)
    buy.set_column("J:J", 48)
    buy.repeat_rows(5)

    original = [b for b in project["bom"] if b.get("shopping_group")]
    b_headers = ["BOM ID", "Original shopping item", "Original target", "Unit", "On hand", "Ordered", "Consumed", "Inventory status", "Specification", "Notes"]
    bom.write_row(0, 0, b_headers, head)
    for r, b in enumerate(original, 1):
        values = [b["id"], b["title"], b["required"], b["unit"], b["on_hand"], b["ordered"], b["consumed"], "Unverified", b["specification"], b["notes"]]
        for c, value in enumerate(values):
            if value is None:
                bom.write(r, c, "Unknown", warning)
            else:
                bom.write(r, c, value, text)
        bom.set_row(r, 60)
    bom.autofilter(0, 0, len(original), len(b_headers) - 1)
    bom.freeze_panes(1, 2)
    bom.set_column("A:A", 26)
    bom.set_column("B:B", 42)
    bom.set_column("C:H", 14)
    bom.set_column("I:J", 65)

    start.set_column("A:A", 37)
    start.set_column("B:C", 20)
    start.set_column("D:D", 49)
    start.set_column("E:J", 12)
    start.merge_range("A1:J2", "Garage cleanup / provisional online prices", title)
    start.merge_range("A3:J3", f"Captured {data['retrieved_on']} / requested ZIP {data['requested_zip']} / USD / project revision {project['revision']}", sub)
    start.merge_range("A5:J6", "Online / indexed prices only. Local store prices and stock for 08854 were NOT confirmed. Tax, shipping, travel and rental costs are excluded. No prices are checkout quotes.", warning)
    start.merge_range("A8:J9", "Start on Compare: update Include (1/0), Target, actual Have units, acquisition and preferred retailer in BLUE. Blank Have means assume missing for this budget ONLY. Filter Buy list after checking inventory.", text)
    start.write_row(11, 0, ["Scenario", "Priced subtotal", "Unpriced needed rows", "Coverage"], head)
    for j, retailer in enumerate(RETAILERS):
        r = 12 + j
        column = ("L", "P", "T")[j]
        values = [c["values"][j][1] for c in caches]
        total = money(sum(v for v in values if isinstance(v, (int, float))))
        missing = sum(c["need"] > 0 and c["values"][j][1] == "" for c in caches)
        start.write(r, 0, retailer, text)
        start.write_formula(r, 1, f"=SUM(Compare!{column}7:{column}{last})", usd, total)
        start.write_formula(r, 2, f'=COUNTIFS(Compare!G7:G{last},">0",Compare!{column}7:{column}{last},"")', num, missing)
        start.write_formula(r, 3, f'=IF(C{r+1}=0,"All included rows have a listed price","INCOMPLETE subtotal; resolve unpriced rows")', text,
                            "All included rows have a listed price" if not missing else "INCOMPLETE subtotal; resolve unpriced rows")
    r = 15
    selected_total = money(sum(c["selected"] for c in caches if isinstance(c["selected"], (int, float))))
    selected_missing = sum(c["need"] > 0 and c["selected"] == "" for c in caches)
    start.write(r, 0, "Mixed-store lowest listed", sub)
    start.write_formula(r, 1, f"=SUM(Compare!V7:V{last})", usd, selected_total)
    start.write_formula(r, 2, f'=COUNTIFS(Compare!G7:G{last},">0",Compare!V7:V{last},"")', num, selected_missing)
    start.write_formula(r, 3, '=IF(C16=0,"Complete only for the included scenario","INCOMPLETE subtotal; resolve unpriced rows")', text,
                        "INCOMPLETE subtotal; resolve unpriced rows" if selected_missing else "Complete only for the included scenario")
    start.merge_range("A18:J19", "Default scenario excludes vacuum purchase/borrow/rent, wardrobe, scrap protection, model-specific vacuum supplies, conditional PPE and optional tools. Their need is NOT declared resolved. Include them or obtain separate quotes when appropriate.", warning)
    start.merge_range("A21:J22", f"{len(items)} comparison rows cover {len(original)} BOM entries (layout kit split into tape/ruler/marker). {sum(o['package_price_usd'] is not None for o in offers)} captured prices / {len(offers)} retailer slots. Alternatives, marketplace sellers and pack differences are documented on Offers.", text)
    start.write_row(24, 0, ["Group", "Selected priced subtotal"], head)
    groups = list(dict.fromkeys(item["group"] for item in items))
    for i, group in enumerate(groups, 25):
        value = money(sum(c["selected"] for item, c in zip(items, caches) if item["group"] == group and isinstance(c["selected"], (int, float))))
        start.write(i, 0, group, text)
        start.write_formula(i, 1, f'=SUMIF(Compare!A7:A{last},A{i+1},Compare!V7:V{last})', usd, value)
    chart = book.add_chart({"type": "bar"})
    chart.add_series({"name": "Selected priced subtotal", "categories": ["Start here", 25, 0, 25 + len(groups) - 1, 0],
                      "values": ["Start here", 25, 1, 25 + len(groups) - 1, 1], "fill": {"color": palette["green"]}})
    chart.set_title({"name": "Included scenario / pre-tax USD"})
    chart.set_legend({"none": True})
    start.insert_chart("E25", chart, {"x_scale": 1.1, "y_scale": 1.1})
    notes_row = 37
    notes = [
        "Whole packages: need / package coverage is rounded UP, then multiplied by package price. Example: one needed headlamp at Lowe's buys a full two-pack.",
        "Respirator basis: one reusable P100 kit is priced as an ALTERNATIVE to two planned N100 disposables. It is not charged twice; size, face seal and suitability remain to verify.",
        "Functional candidates are not exact matches or endorsements. Colors, sizes, ratings and seller channels differ; review Offers and the original safety checklist before choosing.",
        "A complete subtotal is complete only for included rows with listed prices. It does not establish stock, local availability, tax, shipping, rental costs or actual inventory.",
        "Conditional paint/material notes remain in controlled-demolition-shopping.md. These prices do not establish an asbestos removal method, a safe cut path, or header/fastener clearance.",
        f"Source project SHA-256: {data['project_source_sha256']}",
        f"Quote facts SHA-256: {hashlib.sha256(path.read_bytes()).hexdigest()}",
        "Build is offline from online-quotes.json. Workbook edits do not change canonical project inventory; record actual counts in the workbench separately.",
    ]
    for i, note in enumerate(notes, notes_row):
        start.merge_range(i, 0, i, 9, note, text)
        start.set_row(i, 33)
    start.freeze_panes(10, 0)
    start.activate()
    book.close()
    with out.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(offers[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(offers)
    result = {"file": out.name, "project_revision": project["revision"], "project_source_sha256": data["project_source_sha256"],
              "quote_facts_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "xlsx_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
              "date": data["retrieved_on"], "zip": data["requested_zip"], "priced_offers": sum(o["package_price_usd"] is not None for o in offers),
              "retailer_slots": len(offers), "included_rows": sum(i["include"] for i in items),
              "default_selected_priced_subtotal_usd": selected_total,
              "default_retailer_priced_subtotals_usd": {ret: money(sum(c["values"][j][1] for c in caches if isinstance(c["values"][j][1], (int, float)))) for j, ret in enumerate(RETAILERS)},
              "tax_shipping_rental": "excluded", "inventory": "unverified", "local_prices_stock": "not confirmed"}
    out.with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quotes", type=Path, default=DEFAULT)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    print(json.dumps(build(args.quotes, args.out), indent=2))
