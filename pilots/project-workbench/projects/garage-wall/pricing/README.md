# Controlled-cleanup provisional price workbook

November 19, 2026. Requested location: **08854**. Currency: USD.

**Historical comparison:** the November 21 [inventory update](../inventory-update.md) supersedes the workbook’s default missing-inventory scenario. These are quoted prices, not actual purchases or today’s buy budget. The current inventory is available as [CSV](../baseline/inventory.csv); the workbook has not been silently repriced or marked with guessed paid amounts. Its source/hash guard intentionally rejects rebuilding against a newer project revision until a deliberate new pricing snapshot is prepared.

Open [controlled-demolition-pricing.xlsx](controlled-demolition-pricing.xlsx).
The workbook contains **79 captured prices in 90 retailer/item slots**, covering
30 comparison rows mapped to the 28 shopping/BOM entries. The layout kit is
split into a tape measure, straightedge and marker for pricing.

Prices were collected from Home Depot, Lowe's and Ace product/category pages
and retailer search-index excerpts. Most are indexed listing prices, with crawl
ages that vary; three selected prices were also visible on opened product pages.
**Prices and stock were not confirmed for a selected local store in 08854.**
Recheck retailer links before buying. Dates describe retrieval, not a local
checkout guarantee. Marketplace sellers, product differences, price conflicts
and unresolved quotes are recorded per offer. No prices were taken from third-party
price-comparison sites or invented for missing offers.

## Use the workbook

- **Start here:** default scenario, retailer subtotals, coverage counts, group
  chart and scope notes. Totals are pre-tax; shipping, travel and rental costs
  are excluded.
- **Compare:** edit BLUE cells for Include (1/0), target quantity, actual units
  already available, acquisition and preferred retailer. Blank inventory means
  assume missing for this provisional budget only; the original November 19 scenario did not yet contain the November 21 ownership audit. Choose a retailer or `Lowest listed` per row.
- **Buy list:** filter by selected retailer/status after inventory. It carries
  selected products, packages, prices, quote IDs and clickable retailer links.
- **Offers:** all 90 priced/unresolved slots, package contents, unit basis,
  source links, capture/crawl dates, seller channel and qualification notes.
  A blank price means unresolved, not free.
- **BOM snapshot:** the original 28 proposal targets and unknown inventory,
  preserved separately from the comparison's normalized quantity bases.

The workbook starts with these **20 included replacement rows**, assuming none
of those items is available: reusable P100 kit, goggles, gloves, 250 sq ft of
6 mil plastic, 60 yd painters tape, 20 yd sealing tape, 20 contractor bags,
two towel rolls, two buckets, sprayer, knife, five blades, scraper, driver,
pliers, tape measure, straightedge, marker, headlamp and mirror.

| Default scenario | Priced subtotal USD | Unpriced included rows |
| --- | ---: | ---: |
| Home Depot candidates | 231.20 | 0 |
| Lowe's candidates | 300.56 | 0 |
| Ace candidates | 261.19 | 0 |
| Lowest listed per row, mixed retailers | 193.42 | 0 |

These are functional candidate baskets; brand, size, color, seller and package
contents differ. The mixed-retailer figure excludes extra shopping trips and
is not a recommendation to visit three stores. Some indexed sale prices may
change or be unavailable locally.

Vacuum acquisition, model-specific vacuum consumables, existing wardrobe,
scrap surface protection, conditional coveralls/shoe covers and optional tools
start excluded. Their need is not resolved. The available vacuum price is a
**purchase reference**, not a rental quote. To include a vacuum purchase,
set Include=1 and acquisition=`Buy if missing`; `Borrow/Rent` leaves its cost
unpriced until an arrangement is known. No rental rate is fabricated.

One reusable P100 kit is a priced alternative to the earlier two-disposable-N100
planning option. The workbook does not charge for two reusable kits or add both
respiratory options. Fit, size and suitability remain to check. The earlier
[safety/material-context checklist](../controlled-demolition-shopping.md)
continues to apply. Jab/wallboard saw entries are optional price references,
not depth-limited tools or permission for blind cuts beside plumbing.

Whole-package costs use `ROUNDUP(needed units / package coverage) × package
price`. For example, one needed Lowe's headlamp buys its full two-pack, while
one needed standard blade still requires a five-blade package. Differing shoe
cover package counts are compared by full package; ambiguous each/pair counts
are not converted. Two dry towel rolls are the budget basis, not two packs.

Workbook edits do not write inventory, purchases, task completion or actual
time back to `project.json`. Record actual project inventory separately.

## Source and rebuild

- [online-quotes.json](online-quotes.json): collected facts, qualifications and
  comparison defaults; bound to project revision 33 and its source hash.
- [controlled-demolition-pricing.csv](controlled-demolition-pricing.csv): flat
  retailer quote export with URLs and unresolved slots.
- [controlled-demolition-pricing.json](controlled-demolition-pricing.json):
  workbook/source hashes, counts and default scenario subtotals.
- [Builder](../../../tools/build_pricing_workbook.py): offline; does not fetch
  new prices or contact retailers. It checks project/quote identity, retailer
  source domains, quote coverage and finite positive priced package quantities.

Optional build dependency: `xlsxwriter==3.3.1`. `openpyxl==3.1.5` was used only
for validation. They were installed in `/tmp/garage-pricing-deps`, not the core
workbench environment; core reporting still requires only the standard library.

From the repository root, using that temporary environment:

```bash
PYTHONPATH=/tmp/garage-pricing-deps python3 pilots/project-workbench/tools/build_pricing_workbook.py
```

To recreate the temporary dependency directory with the available `uv`:

```bash
uv pip install --python /usr/bin/python3 --target /tmp/garage-pricing-deps xlsxwriter==3.3.1 openpyxl==3.1.5
```

The generated workbook includes cached default results for readers that do not
calculate immediately. It uses ordinary Excel formulas and auto recalculation,
with no macros, external workbook links or live price connections. Later
project revisions require a deliberate quote-snapshot update before rebuilding;
prices are not silently refreshed or claimed current.
