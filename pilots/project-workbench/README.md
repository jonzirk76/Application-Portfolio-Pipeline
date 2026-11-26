# Physical project workbench

A local project record connecting progress, issues, materials, equipment and spatial
models. The first field project is the garage wall repair. Stages are tasks and BOM
entries within one workbench, not separate products.

The [current repair plan](projects/garage-wall/repair-plan.md) uses a provisional
**12½″ × 38″ coverage envelope** with two rectangular panels around an **8″-high
full-width access band**. At the retained 16¼″ bottom offset, lower/upper boards
are **12½″ × 16¼″** and **12½″ × 13¾″**; the clear band is **11″ × 8″** to the right
stud side. Leave side pieces out now. A separate removable drywall cover spans
the shared left backer and right stud, ending at the block wall. Actual cover
overlap/cuts and support/fastener fit remain to verify. Keep screws exposed and
finish later. Permanent access may require top/bottom trimming, left/right backing
and small side infill; its dimensions and quantities remain TBD. The two-L and
single-panel/internal-cutout routes are superseded.

Start with the [field worksheet](projects/garage-wall/field-worksheet.md),
[summary](projects/garage-wall/baseline/summary.md) and
[current cut package](projects/garage-wall/baseline/cut-package.zip).
The existing wall has a single unmarked ⅝″ layer; laundry room beyond, block wall
perpendicular on the right. Board/assembly compatibility remains to establish.
Rasping is complete. No installed repair board/header or successful physical access
trial is claimed.

## Inventory and shopping

**November 26 order, revision 49:** three USG Sheetrock Brand 141125 repair panels
(⅝″ Type X, 23⅝″ square) are ordered from Home Depot, expected **November 27**.
Receipt and condition remain pending; paid total is unknown. This replaces the
full-sheet purchase target. One panel per repair/cover part provides adjustment stock.
See the [provisional arrival work card](projects/garage-wall/morning-2026-11-27.md).

**November 26 dry fit, revision 48:** backing is cut at 35″ and 11″ with reported
1″ × 3½″ section. The header sits on the side piece with 1⅜″ exposed below the
opening top; both clear piping as dry-fitted, with no screw fastening reported.
Actual hole/full-coverage height and bottom datums need reconciliation before
final board cuts. The viewer illustrates the stacked arrangement; pipe depth/gap
and derived bottom registration remain explicitly schematic.

**November 26 update, revision 47:** the owner has acquired tape, compound,
1¼″ drywall screws and blocking. The availability record confirms those categories
without inventing exact package counts, wood dimensions or consumption. Boards
were subsequently ordered; see the revision 49 order update above. The
[current worksheet](projects/garage-wall/field-worksheet.md) scopes backing preparation
and independent installation where fit/fastener paths are verified, without a
compound bed. No installation or new actual duration is inferred.

The [November 23 purchase/mockup kit](projects/garage-wall/purchase-and-mockup.md)
provides a [stock list CSV](projects/garage-wall/repair-purchase-list.csv),
[conditional store-cut card](projects/garage-wall/store-cut-card.md) and
[two-hour morning proposal](projects/garage-wall/morning-2026-11-23.md).
Buy stock independently of the final mockup; confirmed cuts or oversized blanks
support home modifications. Planned store is Ace in Chester, with drywall stock,
cutting and vehicle fit unconfirmed. A rip may need a crosscut for transport.
Revision 45 adds true-size panel/backing mockups to the purchasing and scheduling work;
acquisition counts and actual time remain unreported. Compound/tape may be bought
now while finishing stays deferred.

[Equipment inventory](projects/garage-wall/baseline/inventory.md) and
[CSV](projects/garage-wall/baseline/inventory.csv) distinguish confirmed availability,
pending acquisitions, explicit absence and unaudited equipment. Evidence separates
owner report, purchase and field use; minimum counts remain distinct from exact
counts and specification fit. The rasp is now confirmed by use. Compatible vacuum
bags and an upgraded filter remain pending/unverified. Inventory feeds BOM reviews
and drawing packages without turning unknown equipment into automatic purchases.
Automatic household-wide inventory synchronization is not implemented.

The [November 19 checklist](projects/garage-wall/controlled-demolition-shopping.md)
and [price workbook](projects/garage-wall/pricing/controlled-demolition-pricing.xlsx)
are historical comparisons. Ownership has since changed; those totals are not
paid amounts or a current shopping budget. Pricing/stock for ZIP 08854 remains
unconfirmed locally. See the [pricing sources/rebuild notes](projects/garage-wall/pricing/README.md).

The upper cavity pipe remains an elbow and leftward run in the viewer. Its earlier
1″ top-gap reference is provisional on the coverage outline. The current stacked
header/side members sit ahead of piping per owner dry fit, with schematic depth
and unverified screw paths. This supersedes the old pipe-separated backing study.
BOM notes distinguish reported member cuts from purchase stock. Hide the repair
boards to inspect it, and use **Show notes in 3D view** for annotation visibility.

Earlier panel-rib and handling-brace studies are superseded. The current rectangular
boards require no narrow side rails or internal cutout. Their old BOM rows have
zero required; future permanent-access backing is a separate unsized later line.

## Run

The [engineering package review workflow](docs/review-workflow.md) adds issued
package checks, part/source navigation, explicit CLI correction proposals and
regeneration with revalidation. It includes an isolated demonstration derived
from frozen garage revision 49. All demonstration changes and decisions are
synthetic; the live field record is preserved.

Generate the headless demonstration from this pilot directory using the drawing
runtime:

```bash
../fluidstack-change-auditor/.venv/bin/python -m workbench --project tests/fixtures/review/residential-r49.json review-demo --out build/review-demo
```

For the browser, run `npm run prepare:review` in `web` before `npm run dev`, then
open `http://127.0.0.1:5174/?review=demo&case=csv&tab=review`. The new **Package
review** tab also checks the default saved project package. See the linked
workflow for supported geometry, correction commands, evidence export and
review instructions.

Core commands require Python 3.10+ and the standard library, with no install.
From the repository root:

```bash
cd pilots/project-workbench
python3 -m workbench check
python3 -m workbench report
python3 -m unittest discover -s tests -v
```

Open `build/garage-wall/summary.md`, `layout.svg`, `worksheet.md` or `bom.csv`
with your usual document/image/spreadsheet tools. Core reports need no web server.
`preliminary.md` provides gross repair-envelope quantities even while the retained
opening is unknown. The SVG then draws the scaled outer envelope and leaves the
opening unsized. See the [current preliminary takeoff](projects/garage-wall/baseline/preliminary.md).
`check` exits 1 for modeled geometry/access conflicts, 2 for invalid records,
and 0 for a valid record that may still have unknowns; inspect the statuses.

## Three.js spatial study

The [interactive viewer](web/README.md) adds orbit/front/side views, the sourced
handle motion, two rectangular repair boards, full-width band and provisional
removable cover (overlap/fasteners TBD). Blank and installed net areas are separate. From
`pilots/project-workbench/web`, run `npm ci` then `npm run dev`;
open **http://127.0.0.1:5174/**. Requires Node 22.12+ and the Python core above.
It is a local geometric study, with editable and labeled position/profile
assumptions. Candidate settings do not change the canonical project or constitute
a cutting plan or clearance approval. See its README for build/test commands.

The **Cut lists & BOM** tab reads canonical cut lists and materials from the
saved revision. All current cardboard tape margins are zero: templates match the
proposed part faces, including the left backer and header. Check wood thickness
separately before final cuts. The panel width includes its right-stud landing. Download the cut-list/BOM
CSVs or the [current drawing package](projects/garage-wall/baseline/cut-package.zip).
It contains DXFs/SVGs, lists, source and hash manifest. Unresolved actual drywall
cuts remain TBD and are omitted from drawings. Unsaved model edits affect only
the separate candidate estimate.

Generate a drawing package with the existing enclosure runtime:

```bash
cd pilots/project-workbench
../fluidstack-change-auditor/.venv/bin/python -m workbench package-cuts --out build/garage-wall/cut-package.zip
```

This reuses the enclosure pilot's `Sheet` DXF/SVG renderer and dependencies.
Core reports also emit `cut-list.csv` and structured `cut_lists` in `report.json`
using only the standard library. `mockup_study` holds sourced provisional trial
inputs separately from field measurements; canonical values override them when
known. See [viewer package details](web/README.md#cut-lists-bom-and-drawing-package).

The canonical record is [project.json](projects/garage-wall/project.json).
Its `repair_strategy.layout` is `top_bottom_deferred_sides`, with
`defer_side_infill_dimensions` true and `cover_right_edge` set to `repair_boundary`.
The initial boards have **2.6042 ft²** combined area. The cover overlaps left/top/
bottom and ends at the right repair boundary; actual overlap and cover area are
unknown. The cardboard/browser example uses 1″, giving a 13½″ × 10″ cover.
The package has two drywall rectangles, five cardboard studies and two proposed
wood-backing drawings; actual cover
and future side pieces are omitted until sized. `opening_x`/`opening_width` remain
unknown for the future narrowed opening; the current band width derives from the
panel width minus stud landing. Future side-infill height/area also remains unknown,
because the permanent design may change top/bottom edges. Historical L/single-panel
records and their CAD/IFC profiles remain supported. IFC still requires cover overlap.

Commands below illustrate the syntax; **the numbers are examples, not site
measurements**. Use a copy of the project when trying them out:

```bash
cp projects/garage-wall/project.json /tmp/garage-practice.json
python3 -m workbench --project /tmp/garage-practice.json measure patch_width 609.6 --unit mm --source 'Practice only'
python3 -m workbench --project /tmp/garage-practice.json measure opening_width 12 --status proposed --source 'Practice candidate'
python3 -m workbench --project /tmp/garage-practice.json bom cover-screws --required 8 --on-hand 4 --ordered 0 --consumed 0 --source 'Practice count'
python3 -m workbench --project /tmp/garage-practice.json issue new-obstruction --title 'Approach obstructed' --blocks layout --evidence 'Practice observation'
python3 -m workbench --project /tmp/garage-practice.json report --out /tmp/garage-practice-report
```

Other commands (`python3 -m workbench --help` lists all):

- `task ID STATUS --evidence TEXT` records progress. Starting/completing work
  requires completed dependencies and resolved blocking issues. Completion
  requires evidence. The seed's pipe replacement is explicitly owner-reported.
- `issue ID --status resolved --evidence TEXT` records a resolution. Reopening
  an issue that blocks a completed task requires reopening that task first.
- `bom ID --specification TEXT --source TEXT` records a material specification.
  Quantity fields are `--required`, `--on-hand`, `--ordered`, `--consumed`.
- `link-model ID URI --title TEXT --source TEXT` registers associated models,
  drawings or evidence. Links are references, not automatically fetched files.
- `envelope PURPOSE x y z width height depth --source TEXT` records measured,
  clearance-inclusive swept envelopes. Purposes: `operation`, `service`,
  `panel_removal`. All six values use inches.
- `obstacle ID x y z width height depth --source TEXT` records an obstruction.
- `survey complete --evidence TEXT` records obstacle survey completeness;
  an empty obstacle list alone does not assert clear access.

## Provisional morning scheduling

Work plans are bounded scopes within project tasks: aim for **about one hour
per plan**, including setup, notes and cleanup, and **about two hours each
available morning**. This is a non-emergency project; the schedule is provisional
and carries no promised finish date. See the [morning work card](projects/garage-wall/baseline/morning.md).

The [November 27 proposal](projects/garage-wall/morning-2026-11-27.md) scopes
receipt checks after delivery plus backing/datum work within two provisional hours.
The dated [November 26 proposal](projects/garage-wall/morning-2026-11-26.md) carried
unfinished procurement forward and scopes backing checks/work to one hour while
boards are pending. The original November 23 proposal remains a dated planning
record. Rasp acquisition is complete by demonstrated availability; no acquisition
or rasping minutes were supplied. The prior 20 demolition minutes remain undated
reported effort, without a fabricated matching plan estimate. Undated unplanned
work contributes to total actuals rather than an assumed morning's budget.

```bash
python3 -m workbench morning
python3 -m workbench morning --date 2026-11-16
```

Without a date, the output proposes the next available morning without changing
the project or claiming you are available on a particular day. For a selected
date, the queue deducts actual minutes logged that day from the 120-minute
target, respects dated plans and prerequisites, and leaves work that will not
fit in the backlog. A past planned date carries forward without a missed-deadline
state. Readiness can use completion of an earlier plan in the same proposal
only when the successor is marked conditional; task/issue prerequisites are not
assumed complete. Deferring a plan removes it from the active proposal.

Work plans store a title, scope, deliverable, task links, original estimate,
remaining estimate, optional date and plan dependencies. `plan` creates/updates
them. These examples use the **practice copy**, not the field project:

```bash
python3 -m workbench --project /tmp/garage-practice.json plan inventory-stock --date 2026-11-16 --source 'Practice available morning'
python3 -m workbench --project /tmp/garage-practice.json log-time measure-wall 30 --date 2026-11-16 --remaining 40 --evidence 'Practice partial measurements; backing still unknown'
python3 -m workbench --project /tmp/garage-practice.json log-time measure-wall 45 --date 2026-11-17 --outcome done --evidence 'Practice scope finished with remaining unknowns listed'
```

`log-time` records actual effort, outcome and evidence separately from the
original estimate. A partial attempt does **not** automatically subtract time
from the remaining estimate: use `--remaining` when you have a better estimate;
otherwise it is retained. Actual time can exceed the target and is still recorded.
Finishing a plan sets its remaining estimate to zero but never automatically
completes a project task or resolves an issue. Use the existing task/issue
commands when their completion conditions are actually met.

For new plans, use `plan ID --title TEXT --scope TEXT --deliverable TEXT --tasks ID
--source TEXT`; the initial estimate defaults to 60 minutes. `--estimate` sets a
new plan's original estimate, while `--remaining` revises unfinished work without
rewriting that original. `--depends-on` links earlier plans; `--undated` removes a
provisional date; `--status deferred` sets a plan aside. Plans above the one-hour
target are marked for splitting and are never silently truncated to fit a morning.
`--resolves-issues ID` explicitly scopes investigation/resolution of an issue
blocking the linked task; it permits proposing that investigation without
clearing the issue or authorizing the blocked execution task.

Dates are local calendar dates in `America/New_York`; no start time has been
assumed. There are no calendar events, reminders, automatic rescheduling writes,
curing-time calculations or automatic estimate-accuracy judgments. Future
calibration can use the original estimates, remaining estimates, session logs
and revision history already retained.

All commands accept `--project PATH` **before** the subcommand. Project writes
validate first, save a previous full snapshot in the project directory's
`.history/`, increment the revision and append action/evidence/time/previous
hash. Reports carry the current source hash and an artifact hash manifest.
Use Git for durable reviewed history; local `.history/` is ignored by Git.
This is a single-writer local file workflow, not a concurrent or tamper-proof store.
Direct JSON editing supports adding tasks, BOM entries and model extensions;
validate it before use. Direct edits do not append command history or snapshots.

## Spatial model and quantities

Optional `access.handle_motion` links a radial observation by
`radius_observation_id`, plus `open_clock`, `closed_clock` (integer 1–12),
`rotation` (`clockwise` or `counterclockwise`) and a nonempty `source`.
The referenced observation must have
`axis: radial_length_in_handle_rotation_plane`. Reports then add
`handle-study.svg` and a local radial-segment study in JSON/preliminary notes.
Coordinates are relative to the pivot, x right/y up when facing the wall.
The study includes arc extrema and respects rotation direction, but does not
populate access envelopes, infer actual handle shape/hand clearance, locate the
pivot in the wall, or approve a rough opening. The garage's sourced 3.5 in,
6-to-9 clockwise motion is drawn as a lower-left quarter-turn.

Gross envelope modeling needs only repair width and height. `repair_envelope`
returns per-layer gross area, perimeter and individual edge reference runs,
independent of the access layout. These are reported separately from the net BOM;
they never become backing stock cuts, sheet orders or an access-fit claim.
The current 12.5 × 38 inch envelope gives 3.2986 ft² gross per layer.
The two rectangles around an 8-inch-high band total 2.6042 ft². The confirmed
1.5-inch stud landing is included in both boards; clear band width is 11 inches.
The current cover ends at the right repair boundary, with left/top/bottom overlap
still unknown. Historical staged records without that boundary setting retain
symmetric overlap about the clear band. Net installed area, rectangular blank
bounds and purchased-sheet area remain distinct; offcut recovery and nesting
are not assumed.

The model's datum is the bottom-left of a **chosen rectangular cutback**, at
the finished wall face: x right, y up, z toward the garage. Negative z is inside
the wall. Measurements are stored in inches; scalar measurement input accepts
inches or mm. Each value is unknown, proposed or measured, with provenance.
The field worksheet can start from a temporary marked reference before a final
cutback is chosen; translate offsets when entering the final layout.

Optional `observations` retain existing field dimensions separately from the
canonical design measurements. Each length records subject, value, inch unit,
measured/proposed status, approximate flag and source. This keeps an existing
hole width distinct from a proposed straightened repair width and from the
smaller retained access opening. Observations appear in the summary and generated
worksheet without automatically supplying access dimensions or BOM quantities.
Reference surfaces and directions may accompany a length. `site_conditions`
record sourced descriptions such as an identified obstruction or adjacent stud/
wall context. Derived position conversions are labeled as calculations rather
than independent measurements. These do not automatically become collision boxes.

Historical `two_l_panels` records remain supported. That strategy constructs complementary six-vertex L profiles around
a real access void; the DXF/SVG and optional IFC exports preserve their notches.
Legacy complete-repair records partition the surrounding board into non-overlapping
rectangular strips. These strips are a geometric partition,
**not a joint/support/cutting recommendation**. Legacy complete-repair cover
studies use a surface-mounted rectangle with uniform overlap on each edge; the
current staged cover instead stops at the right repair boundary. A cover
extending beyond the modeled cutback is flagged for a larger wall/support model,
rather than assumed supported by adjacent wall.

Fixed board area = (cutback area − rough-opening area) / 144 ft².
Cover area = (opening width + 2 × overlap) × (opening height + 2 × overlap) / 144 ft².
These are net takeoff areas, separate from purchased sheets. Sheet quantities
need actual stock sizes, a cutting layout and waste allowance. Hardware, backing
and finish quantities remain manual until their details are established.

Inventory distinguishes **currently available** stock, **outstanding** orders and
**cumulative consumed** material. It never treats uncounted stock as zero.
Remaining = max(required − consumed, 0); to buy = max(remaining − available − ordered, 0).
Dependent quantities remain unknown when any input is missing. Specifications,
units, source and task/model links stay with each line. No pricing, purchase
orders, nesting optimization, inventory reservations or supplier integration.

Access screening compares operation/service envelope projections to the rough
opening and all three envelope boxes against surveyed obstacle boxes. Touching
counts as conflict. Panel-removal envelopes are checked against obstacles, not
squeezed through the rough opening. A measured layout, all three envelopes and
a recorded complete survey are needed even for `preliminary_fit`; missing inputs
produce `unknown`. The boxes must enclose the entire relevant motion, hands,
tools and required clearance. They may overstate a conflict; they cannot prove
ergonomic reach, hardware performance or wall assembly suitability. Record a
physical trial. A conflict supports revising the layout/assembly or considering
an alternate arrangement; no alternate is automatically recommended.

## Optional IFC / Bonsai handoff

Once cutback/opening dimensions, board thickness and cover overlap exist, use
the existing auditor's installed IfcOpenShell environment without installing a
second dependency stack:

```bash
../fluidstack-change-auditor/.venv/bin/python -m workbench export-ifc
../fluidstack-change-auditor/.venv/bin/python -m unittest discover -s tests -v
```

If that environment is absent, provision it using the existing pilot's README.
`export-ifc` intentionally refuses the unmeasured initial record; it never creates
placeholder construction dimensions. Proposed dimensions may be exported and are
marked as a study. IFC4 contains separate `IfcPlate` fixed strips and cover, with
a real opening between strips, optional obstacle/envelope proxies, stable
component GlobalIds, revision and source hash properties. IFC uses meters and
Z-up: workbench (x, y, z) maps to IFC (X=x, Y=−z, Z=y). Open the IFC in Bonsai
for further model work and register the authored revision using `link-model`.
The original beam auditor does not support arbitrary plate/proxy comparison;
this model's export does not expand that auditor's supported scope.

See the [validation record](docs/validation.md) for executed checks and outstanding
field/model work, and the [project plan](../../docs/garage-repair-project.md).
