# Validation record

November 15, 2026. Code behavior is verified against synthetic measurements;
the owner's quick site measurements are recorded as reported; repair and access
suitability remain unverified.

## Executed

From `pilots/project-workbench/`:

| Command / inspection | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -q` | 23 passed, 2 optional IFC tests skipped under system Python 3.10 |
| `../fluidstack-change-auditor/.venv/bin/python -m unittest discover -s tests -q` | All 25 passed under existing Python 3.12 / IfcOpenShell runtime |
| `../fluidstack-change-auditor/.venv/bin/ruff check workbench tests` | Passed |
| `python3 -m workbench check` | Valid initial record; geometry and access explicitly unknown |
| `python3 -m workbench report --out projects/garage-wall/baseline` | Generated summary, morning work card, worksheet, BOM CSV, SVG, JSON and source/artifact hash manifest |
| `python3 -m workbench morning` | Remaining essentials now provisionally 30 min, original estimate 60 min retained; inventory adds an optional 60 min; original broad survey plans deferred |
| Initial SVG rendered with ImageMagick and visually inspected | Labels legible; symbolic unknown layout is explicitly marked; no measured dimensions shown |

The tests cover unknown quantities/stock, independent net fixed/cover area
expectations, out-of-bounds opening/cover rejection, stock/order/consumption
accounting, opening fit versus 3D obstacle interference (including touching and
depth separation), panel removal outside the opening, incomplete surveys,
reference/cycle/completion validation, finite numeric dimensions, CLI mm input,
revision snapshots/hash continuity, blocked completion, issue resolution, rejected
edits preserving the source, stale-edit detection, deterministic reports and
parseable SVG. Real IFC tessellation verifies a void at the opening, a separate
cover in the correct position with Z-up elevation, stable component identities
across revisions, and refusal to export unmeasured placeholders.

Ten scheduling tests additionally verify the 120-minute morning target,
conditional sequencing, reordered plan dependencies, issue/task gates and
investigation scopes, optional dates/future-date exclusion/carryover, actual-time
budget consumption and overruns, completed/deferred plan exclusion, invalid
dates/references/cycles/minutes, older records without scheduling, CLI partial
and completed attempts, preservation of original estimates, revised remaining
estimates and date changes, and plan completion leaving project tasks unchanged.

The IFC tests create **synthetic temporary models**, not models of the owner's
garage. The existing beam/enclosure pilot was not changed, and its broader test
suite was not rerun for this isolated workbench.

Field observations are separately validated and shown in reports. A regression
case verifies that an existing full-hole width and proposed straightened repair
width do not become retained access dimensions or produce premature BOM takeoffs.
Tests now use a frozen unmeasured fixture in `tests/fixtures/project.json` so
updates to the live project's measurements and plans do not invalidate test setup.
An additional case checks sourced qualitative site conditions, reference-surface
retention in JSON, explicit 4.1875 in rendering without rounding away sixteenth-
inch values, and that point/edge observations do not invent collision geometry.

Revision 6 field-only update: project validation and report regeneration passed;
checks confirmed the pipe reference and proposed repair width were preserved,
backing footage remains unknown, and no actual minutes or access-fit claim were
invented. The 25-test code suite above was previously executed; it was not rerun
for this data/document-only update.

## Field state and outstanding work

- [Initial project](../projects/garage-wall/project.json): one owner-reported
  plumbing replacement task complete; eleven follow-on tasks and six open issues.
  That report does not establish an inspected plumbing repair.
- Owner quick measurements: current **full repair hole** approximately 8.5 in
  stud-to-cut-edge width and 35 in height; expected straightened width about 9 in.
  These are separate field observations. The canonical repair envelope is a
  **proposed** 9 × 35 in study; final straightened height/support edges are not
  confirmed. The retained access opening remains unsized and unpositioned.
- Existing drywall thickness is owner-measured **5/8 in** (0.625 in), stored as
  measured with source. Board type and layer count are unconfirmed. Inventory
  and required manual BOM quantities remain unknown. No dimensions are inferred
  from the photograph; the chat photo is not a calibrated survey or repository file.
- Added sourced references: cavity depth 4.1875 in from finished face, slop sink
  edge gap 2.25 in, right stud against block wall, pipe center offset 3 in from
  right stud side, valve pivot 16 in below current hole top. The stud-plane/pipe
  clarification is resolved: pipe widest/frontmost point is 4.5 in in front of
  the stud plane, or **3.875 in in front of the finished face**, calculated from
  the 0.625 in plane offset. Valve pivot is approximately **19 in above current
  hole bottom** (35 − 16). These calculations locate references; they do not
  assert free clearance, a final opening or complete pipe/sink geometry.
- Wall adjacency, assembly requirements, board identification/layer count, backing,
  fastener zones and repair/cavity condition need evidence.
- Support observations now identify right stud and bottom horizontal member,
  no top crossmember or stud at the left cut edge, and another stud 6 in left
  of the full repair hole. The BOM scopes added backing to the top/left;
  footage, strip dimensions and attachment details remain unknown. No backing
  installation or final cut plan is claimed. Retained-opening/cover supports
  remain a separate detail. The owner confirms the earlier widest-point pipe
  measurement as the relevant obstruction; typical-pipe measurement is deferred.
- The [field worksheet](../projects/garage-wall/field-worksheet.md) is ready for
  the owner and shortened to omit repeated full-hole/thickness measurements.
  Remaining essentials, a supported cutback/opening layout, cutting plan,
  material selection and a physical operating/removal trial are outstanding.
- Scheduling is development-stage and provisional: target 60-minute plans and
  120-minute available mornings. The original broad survey plans are deferred;
  one focused missing-facts plan and inventory are active and undated. The owner
  reported quick field work but no actual minutes; no duration has been invented.
  The remaining estimate is reduced to 30 minutes after supplied facts, without
  changing the original hour estimate or inventing elapsed effort.
  Subsequent repair tasks need
  scoped plans after measurement. Actual estimate accuracy, calendar/reminder
  integration, material lead times and curing/elapsed-time scheduling are unverified
  or unimplemented; there is no promised completion date or automatic calibration.
- No measured garage IFC exists yet. Native Bonsai opening/editing of this
  workbench's export and the actual field fit have not been performed. IFC
  tessellation is verified through IfcOpenShell, not an independent authoring app.
- Current geometry is a rectangular cutback with an offset rectangular opening
  and uniform-overlap surface-mounted cover study. It models no framing,
  fastener placement, gypsum layer specification, curved pipe/valve geometry or
  future access mechanism. Obstacles and swept clearances are bounding boxes.
- A `preliminary_fit` is only a screening result. It does not certify service
  utility, ergonomic reach, wall requirements or suitability of a temporary cover.
- Edits are single-writer local JSON with local revision backups; no multi-user
  locking, automatic external-model revision detection, restoration command or
  tamper-proof history. Direct JSON edits need explicit validation and Git review.
- No purchases, communications, deployment, commits or physical work performed.
