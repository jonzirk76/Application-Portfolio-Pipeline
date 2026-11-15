# Physical project workbench

A local project record connecting tasks, issues, materials and spatial models.
The first real project is the owner's garage drywall repair and tight valve
access. This is one reusable workbench; repair stages are tasks and BOM entries,
not separate products.

Start with the [field worksheet](projects/garage-wall/field-worksheet.md) and
[project summary](projects/garage-wall/baseline/summary.md). The record contains
owner-reported pipe replacement, photo context and quick measurements of the full
hole: approximately 8.5 in wide by 35 in high, with 9 in width expected after
straightening. These describe the repair boundary; the retained access opening,
stock and access feasibility remain unresolved. Existing drywall thickness is
reported as **5/8 in**; board type and number of layers are still unconfirmed.
Field references now also locate the cavity depth, slop sink edge gap, right
stud/block-wall context, pipe offset/projection and valve pivot. See the summary
for their distinct reference surfaces and the two derived position conversions.

## Run

Core commands require Python 3.10+ and the standard library, with no install.
From the repository root:

```bash
cd pilots/project-workbench
python3 -m workbench check
python3 -m workbench report
python3 -m unittest discover -s tests -v
```

Open `build/garage-wall/summary.md`, `layout.svg`, `worksheet.md` or `bom.csv`
with your usual document/image/spreadsheet tools. There is no web server.
`check` exits 1 for modeled geometry/access conflicts, 2 for invalid records,
and 0 for a valid record that may still have unknowns; inspect the statuses.

The canonical record is [project.json](projects/garage-wall/project.json).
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

After the owner's quick full-hole measurements, the two original survey scopes
are deferred in favor of confirming only the missing patch/access essentials.
After the additional cavity/pipe/valve measurements, that plan has a provisional
**30 minutes remaining**, while its original 60-minute estimate is retained.
Inventory is an optional additional hour. The rest of the repair stays
in the task backlog until measurements support useful one-hour plans. Original
plan estimates remain in history; no actual minutes were supplied for the quick
measurements.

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

Cutback width/height and an offset rough-opening rectangle define non-overlapping
fixed board strips around a real void. These strips are a geometric partition,
**not a joint/support/cutting recommendation**. The temporary cover study assumes
a separate surface-mounted rectangle with uniform overlap on each edge. A cover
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
