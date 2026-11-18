# Garage repair: first field project for the workbench

Created November 15, 2026 from the owner's description and photo. The immediate
goal is to patch most damaged drywall while leaving useful valve access under a
removable screwed-on drywall cover. A later access assembly must support real
operation/service needs; an alternate arrangement remains possible.

Implement the functions in one [project workbench](../pilots/project-workbench/README.md),
with [one garage project record](../pilots/project-workbench/projects/garage-wall/project.json).
Repair stages do not each require a product. Keep program intent here and field
state, functions, evidence and validation under the pilot.

## Current direction — November 18

The initial repair uses **two detachable rectangular boards above and below a
full-width provisional access opening**, with a **third temporary screwed-on
cover**. The initial boards have no side returns or notches. Add side infill
later, preferably from suitable scraps if actually available. Leave screw heads
accessible and defer tape, compound, paint and permanent access design until
after the initial wall repair/trial. No installation or final cuts are reported.

The temporary cover attaches to the **existing right stud** and **shared left
backer** used by the repair boards. Its width follows the initial full-width
access band, not the later narrowed opening. Detail overlap, edge distances,
backer section, screw retention and screwdriver approach separately. Three
initial cut pieces are not three purchased sheets.

The right-pipe measurement is corrected: **4.5 in of clear air from exposed
stud face to the nearest tangent plane of the widest fitting**. Earlier
frontmost/farthest-face interpretations are superseded. The near surface is
z=+3.875 in from finished drywall face. Add fitting radius to locate the center;
the viewer's 2 in assumed radius gives center z=+5.875 in. Profile/X remain
schematic and the fitting radius is editable without changing the measured gap.

The owner accepts this corrected layout for the **cardboard mock-up study**.
The [one-hour work card](../pilots/project-workbench/projects/garage-wall/mock-up-study.md)
is ready, with example template sizes, trial steps and a return record. This
acceptance advances planning to the field study; actual study results, final
cut dimensions and installation are still pending.

The viewer now has a **Cut lists & BOM** tab backed by the saved revision.
Canonical drywall cuts remain partial until opening dimensions are selected;
the separate saved cardboard study gives provisional blanks. Its 1 in tape
margin applies only at existing-wall edges of the repair templates, producing
11 × 15 in lower and 11 × 14 in upper blanks around unchanged nominal outlines.
The cover remains 11 × 10 in with its own overlap.

The [cut drawing ZIP](../pilots/project-workbench/projects/garage-wall/baseline/cut-package.zip)
reuses the enclosure pilot's DXF/SVG renderer. It contains known drawings,
cut-list/BOM CSVs, the canonical source and hash manifest; missing drywall
dimensions are explicitly unresolved. Unsaved model candidates affect only the
separate candidate estimate. Cardboard overlap does not increase drywall orders.

The owner **reversed the existing handle 180 degrees and reports no more
clash**. Existing handle hardware was described as symmetrical, with a bolt and
washer. Record this observed solution for this valve, without generalizing to
other valves. Stud relief remains rejected; no new handle/donor valve is needed.
Owner-confirmed cavity dryness and no leaks complete the baseline condition
record. Retained opening/backing/cover layout and the installed-cover trial remain.

The lever measures 3.5 in pivot-to-tip. Facing the wall, it is open at 6 o'clock,
closed at 9 o'clock, and closes clockwise. The [local reach drawing](../pilots/project-workbench/projects/garage-wall/baseline/handle-study.svg)
models that lower-left quarter-turn separately from the missing hand/tool/depth
envelope. With the pivot 16 in below current hole top, the idealized open tip is
19.5 in below it. This does not select an access-opening size or absolute pivot x.

The block wall runs **perpendicular** to the repair wall on its right side;
there is **no block wall behind this repair**. The owner now confirms a **laundry
room beyond the repair wall** and **one existing garage-side layer of 5/8 in
drywall, with no visible markings**. This corrects the earlier interpretation of
the corner and settles adjacency/layer count without identifying board type.

We have enough for a [preliminary model and takeoff](../pilots/project-workbench/projects/garage-wall/baseline/preliminary.md):
proposed 9 × 35 in repair envelope, measured 5/8 in existing board, gross area
2.1875 ft² per layer and 44 in of top/left backing reference run. No retained
opening, stock-cut sizes, hardware quantities or purchase counts are invented.
Remaining condition/separation-detail notes have a provisional 30-minute allowance,
with the original hour estimate retained; inventory remains an optional hour.
The garage/laundry boundary makes separation repair and access-cover suitability
a material-selection question. No hourly wall rating or mandatory rated door is
inferred. Opening/cover detailing and physical trials follow.

The current remaining review concerns the garage/laundry separation and access
cover detail; repeat baseline leak/dryness checks are not requested. No formal
pressure-test result or successful installed-cover trial is inferred.

The [Three.js viewer](../pilots/project-workbench/web/README.md) now provides
orbit/front/side views, the sourced valve motion and editable candidate opening,
two-board repair and separate cover geometry with live net-area and rectangular
blank takeoff. The boards can be hidden to inspect the cavity. It reads a
revision/hash-bound snapshot of the field project. Registration/profile guesses
are labeled and editable; browser candidates do not select field dimensions,
alter canonical JSON or establish 3D access fit. The viewer is local, not published.

## What is known

- The owner reports replacing pipes and an extremely tight valve-access space.
- The photo shows exposed vertical piping/valve, irregular broken drywall edges,
  a nearby right-side PVC assembly/corner and an unidentified object at left.
- The initial cover is intended to be removable drywall attached with screws.
- The photo supplies context, not scale, material identification, wall adjacency,
  verified backing or clearance measurements. The attachment itself is not in Git.
- November 15 quick measurements: the **full hole to repair** is approximately
  8.5 in from stud to cut drywall edge and 35 in high. The owner expects about
  9 in width after straightening. These do not size the retained access opening.
  The model records a provisional 9 × 35 in repair envelope; final straightened
  height and supported cut edges remain unconfirmed.
- The owner measured existing drywall thickness as **5/8 in** (0.625 in).
  Board type, number of layers and wall assembly requirements remain unconfirmed.
- Additional field references: cavity depth **4 3/16 in from the drywall face**;
  full-hole edge to left slop sink edge **2¼ in**; right stud against block wall;
  pipe center **3 in from the right stud side**; valve handle pivot **16 in down
  from the current hole top**. Its elevation is approximately **19 in above the
  current bottom**, derived from the reported 35 in hole height.
- The owner clarified that the exposed stud/valve plane is **5/8 in behind the
  finished drywall face**. The right-side pipe's nearest tangent plane at its widest fitting is
  **4½ in forward of the stud plane**, equivalent to **3⅞ in forward of the
  finished face**. This is the clear gap to the near surface, not a pipe diameter or far-face location.
- The owner confirms that this widest right-pipe point is the relevant nearest
  obstruction at valve height. No typical-pipe remeasurement is needed for the
  current pass. Existing patch supports are the right stud and bottom horizontal
  member (owner's "footer"). There is no top crossmember or stud at the left cut
  edge; a separate stud is **6 in left of the repair hole**. Add top/left backing
  strips to the plan/BOM, with stock sizes, lengths and attachment details pending.
- November 16: the handle reportedly **touches the right stud when closed**;
  the owner's hand is approximately **1½ in thick and 3½ in wide**. Record the
  contact separately from missing full swept geometry. These dimensions do not
  establish a gripping orientation or a minimum opening size. Whether the
  contact interferes with normal full travel or usable grip remains to confirm.
- Subsequent November 16 report confirms slight leftward pipe displacement
  during shutoff in the handle/stud contact arrangement. Treat this as active
  operating interference to resolve before concealment. The owner proposes
  localized relief of the right wood member; its role/attachments and a suitable
  relief detail remain unverified. See the [interference review](../pilots/project-workbench/projects/garage-wall/clearance-review.md).
  Repeated loaded operation is not requested for further measurement. Review
  the member and plumbing/support first, then verify operation after resolution.
- The owner additionally reports ceiling joists parallel to this wall and
  estimates only 1/4–1/2 in of relief across the 1.5 in thickness. Preserve this
  as a proposed range, not a selected cut or a nonbearing determination. Review
  the top connection/load path and local relief height/extent; no repeated
  joist-direction or loaded-motion measurement is requested.
- The wood wall reportedly does not continue upstairs, while the upper exterior
  wall aligns with the block-wall edge. Its top connection is concealed and
  viewing it would require more opening. Record this evidence as strengthening
  the finish-framing hypothesis, not a bearing determination. Continue
  provisional layout/BOM work without additional survey demolition; keep the
  existing member intact; relief was subsequently rejected on November 17.
- The earlier identification priority was a manufacturer-compatible compact/T-handle
  conversion for the existing valve. Manufacturer catalogs establish this as
  an option for some series/sizes, not this unidentified valve. A conditional
  BOM line retains the option without selecting a part or purchasing quantity;
  that investigation is now deferred. Everbilt branding and a nominal 1/2 in
  body marking are recorded; no exact model or compatible replacement is selected.

## Immediate work

The [field worksheet](../pilots/project-workbench/projects/garage-wall/field-worksheet.md)
reuses the quick full-hole measurements. The remaining review is the
board/assembly and garage/laundry repair/access-cover detail; adjacency, layer
count, dryness and no-leak observations are already recorded. Inventory is an
optional second session. A new provisional one-hour plan uses paper/cardboard
to choose the initial opening height/elevation, full-width cover, shared left
backer/right-stud support and screwdriver approach before selecting cuts. No final cutback or access size is assumed.

Enter measurements with source and measured/proposed status. Choose supported
cutback edges and compare a rough opening against the actual operating/approach
envelope. Generate combined net repair-board and separate cover takeoffs; establish the actual sheet
cutting plan, backing and fastener details separately. Track outstanding
conditions as linked issues, rather than hiding them in a project completion
percentage. Record the temporary cover fit and physical operating/removal trial.

## Available time and provisional schedule

The owner has limited day-to-day free time and reports this is not yet an
emergency. Scope provisional work plans to **about one hour**, including setup,
recording and cleanup. Attempt **about two hours each available morning**.
These are planning targets, not deadlines or a commitment to work every day.

The workbench proposes a morning queue with task/issue and plan dependencies,
optional dates and carryover. The current proposal is **60 minutes for the
accepted cardboard study**, followed by an **optional 60 minutes for inventory**,
undated. The remaining wall/assembly review retains its 30-minute allowance
(original estimate 60 minutes) for another session. Earlier
surveys and the interference review are deferred; their original estimates and
remaining allowances are retained without claiming completion or actual time.
Do not repeat supplied dimensions or investigate rejected stud relief.
The layout mock-up is now first in the next available morning queue. Leave
installation unscoped until site facts
support realistic one-hour outcomes. At the end of a timebox, record partial or completed scope,
actual minutes and the next step; revise the remaining estimate when useful.

Preserve original estimates separately from actual effort. We can assess time
estimation later; the current development stage needs usable work scopes and
records, rather than an automated performance score or a promised completion
date. No calendar start time, reminders or external events are assumed.

## Model continuity

The JSON record is the initial parametric model; SVG and BOM/JSON reports carry
its source hash. When dimensions exist, the same model exports IFC4 using the
repository's existing IfcOpenShell runtime, with stable component identities.
Keep measured physical references separate from proposed access geometry and
register authored models/drawings with their provenance.

Later, add the access assembly, material/fastener choices and measured swept
envelopes for operation, service and panel removal. Screen these against the
opening and surrounding obstacles, then physically verify. If utility cannot be
met, retain the conflicting constraints as evidence for comparing a revised
opening, different access assembly or alternate arrangement. Plumbing relocation
is not assumed by the current scope.

## Current limits

The initial state is a valid project record with unresolved geometry, inventory
and access suitability. No construction dimensions, wall compliance determination,
fastener layout, field verification, purchasing or repair completion is claimed.
The workbench's code verification is recorded separately from those site facts.
