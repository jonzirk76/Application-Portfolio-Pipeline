# Garage repair: first field project for the workbench

Created November 15, 2026 from the owner's description and photo. The immediate
goal is to patch most damaged drywall while leaving useful valve access under a
removable screwed-on drywall cover. A later access assembly must support real
operation/service needs; an alternate arrangement remains possible.

Implement the functions in one [project workbench](../pilots/project-workbench/README.md),
with [one garage project record](../pilots/project-workbench/projects/garage-wall/project.json).
Repair stages do not each require a product. Keep program intent here and field
state, functions, evidence and validation under the pilot.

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
  finished drywall face**. The right-side pipe's widest/frontmost point is
  **4½ in forward of the stud plane**, equivalent to **3⅞ in forward of the
  finished face**. This is a located pipe point, not a free-clearance envelope.
- The owner confirms that this widest right-pipe point is the relevant nearest
  obstruction at valve height. No typical-pipe remeasurement is needed for the
  current pass. Existing patch supports are the right stud and bottom horizontal
  member (owner's "footer"). There is no top crossmember or stud at the left cut
  edge; a separate stud is **6 in left of the repair hole**. Add top/left backing
  strips to the plan/BOM, with stock sizes, lengths and attachment details pending.

## Immediate work

The [field worksheet](../pilots/project-workbench/projects/garage-wall/field-worksheet.md)
now reuses the quick full-hole measurements. Focus the next hour on wall
layer count/board identification and adjacency, visible backing, and valve position/practical
approach. A sketch can replace detailed coordinate tables for this first pass;
a repeated multi-point opening survey is not requested. Inventory is an optional
second session. No final cutback or access size is assumed. Resolve wall assembly
requirements and record repair/
cavity checks before committing to materials or concealment.

Enter measurements with source and measured/proposed status. Choose supported
cutback edges and compare a rough opening against the actual operating/approach
envelope. Generate net fixed-patch and cover takeoffs; establish the actual sheet
cutting plan, backing and fastener details separately. Track outstanding
conditions as linked issues, rather than hiding them in a project completion
percentage. Record the temporary cover fit and physical operating/removal trial.

## Available time and provisional schedule

The owner has limited day-to-day free time and reports this is not yet an
emergency. Scope provisional work plans to **about one hour**, including setup,
recording and cleanup. Attempt **about two hours each available morning**.
These are planning targets, not deadlines or a commitment to work every day.

The workbench proposes a morning queue with task/issue and plan dependencies,
optional dates and carryover. After the quick measurements, the original wall
and valve survey scopes are deferred in favor of the reduced remaining check:
currently **30 provisional minutes**, with the original hour estimate retained.
Record practical handle operation and remaining wall/condition facts without
repeating supplied dimensions. Keep inventory as an optional second/later hour.
Leave subsequent repair tasks unscoped until site facts support realistic
one-hour outcomes. At the end of a timebox, record partial or completed scope,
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
