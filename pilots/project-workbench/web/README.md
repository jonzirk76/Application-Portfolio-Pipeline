# Garage repair in Three.js

November 26 revision 48: provisional **12½″ × 38″ coverage**, two rectangular boards and an
**8″-high full-width band**. Lower/upper blanks are **12½″ × 16¼″ / 12½″ × 13¾″**.
Side pieces are omitted now. Temporary cover attaches to the shared left backer
and right stud, ending at the block wall; overlap and fasteners remain to select.
Permanent access, additional side backing and small infill pieces are later work.
See the [repair plan](../projects/garage-wall/repair-plan.md).

A local interactive spatial study of the field project. Uses Three.js 0.187.0
directly, with OrbitControls and Vite; no IFC conversion, backend, account,
external model service or runtime CDN is required.

## Run

Requires Node 22.12+ and the workbench's Python 3.10+ core.

```bash
cd pilots/project-workbench/web
npm ci
npm run dev
```

Open **http://127.0.0.1:5174/**. The server binds to loopback only. `predev` and
`prebuild` generate a validated, hash-bound report from the canonical
`../projects/garage-wall/project.json` into ignored `public/data/`. After a field
update, run `npm run prepare:data` and reload. The UI shows its snapshot revision
and source hash; it does not silently synchronize or edit the project.

```bash
npm test
npm run build
npm run preview
npx playwright install chromium
npm run test:e2e
```

On the current machine, Chromium is cached in `/tmp/workbench-playwright`; use
`PLAYWRIGHT_BROWSERS_PATH=/tmp/workbench-playwright npm run test:e2e` to reuse it.
Browser tests start the dev server if needed. This environment requires loopback
network permission for the server/browser; that is not an application feature.

`dist/` is a self-contained static build including the project-report snapshot.
Serve it over HTTP using `npm run preview` or another static server. Opening the
source `index.html` directly from disk does not run the module/data loading.
No deployment or external publication is part of this pilot.

## Cut lists, BOM and drawing package

The **Cut lists & BOM** tab reads the saved report's `cut_lists` and `bom`.
It shows partial canonical drywall dimensions, proposed cardboard blanks and
their nominal drywall outlines, opening marks/cut sequence, initial/later materials,
CSV downloads, printing and a drawing ZIP download. Model candidates update
only the separately labeled unsaved estimate. Switching tabs preserves the
model state; keyboard arrows/Home/End navigate tabs. Wide tables scroll within
the page on mobile.

Canonical drywall has two rectangular repair blanks, **12½″ × 16¼″** and
**12½″ × 13¾″**, totaling **2.6042 ft²**. Their shop-cut band-facing edges leave an
8″ height open. Clear width to the right stud is 11″; blanks include its 1½″ landing.
No side pieces, notches or internal cutout. Actual cover overlap/cut size remains
unknown and has no drywall drawing. Future side sizes await permanent access design.

Cardboard has **zero added tape margins**. Panel blanks are the true-size
**12½″ × 16¼″ / 12½″ × 13¾″** faces. Final board cuts are on hold pending actual
hole/full-coverage height and footer/bottom registration. Backing templates are
the reported **3½″ × 35″** side and **11″ × 3½″** header cuts. The header sits on
the side member, exposing 1⅜″ below the opening top. Reported thickness is **1″**;
cardboard checks only the face. They are dry-fitted, not screw-fastened.
The 38″ coverage target is retained provisionally, deriving a 1⅝″ side-bottom
offset rather than measuring one. Copper depth now illustrates the reported
behind-backer/no-contact fit; its ¼″ drawing gap is not a measured clearance.
The provisional cover example
is **13½″ × 10″**, using 1″ left/top/bottom overlap and ending flush at the right repair
edge. It receives no tape margin. This example does not select a drywall cover cut.

`prepare:data` also invokes `workbench package-cuts` with the enclosure pilot's
existing `.venv/bin/python`. Override the runtime with
`WORKBENCH_DRAWING_PYTHON=/path/to/python` if needed. It needs the existing
enclosure dependencies (`ezdxf` and IfcOpenShell); no new dependency installation
was needed here. The standard-library report command remains independent of
the optional drawing runtime. Missing runtimes leave package download unavailable;
generation errors fail the build and remove any previous archive.

Packages reuse `fluidstack-change-auditor/enclosure/drawings.py:Sheet` and include
inch DXFs at 1:1 model-space size, SVG review sheets, cut-list/BOM CSVs, the
source project, cut-list JSON and a SHA-256 manifest. Two drywall and three
cardboard drawings have simple W-CUT exterior contours; cardboard repair sheets
also mark the nominal board outline in W-DRYWALL-MARK. Actual cover and future
side pieces are unresolved and listed as omitted. No access-cut/guide or rib
contours are emitted for the current design.
SVG page scaling is for review, not a full-size paper template. No sheet nesting,
kerf/waste allowance, purchase count or external CAD round trip is claimed.

The ZIP is offered only when its metadata revision/source hash matches the
displayed report. Archive hash and each member hash permit verification. A static
build includes the package; serving it requires no Python backend.

## What to explore

The two-rectangle candidate appears by default. Change the band height/bottom
position or study provisional cover overlap/removal. The cover reaches the right
repair boundary and shares the left backer; it is not a handling brace. Its example
is visible with **Show provisional cover (overlap study)**. Keep the panel screws
exposed; final cover cuts and fastener positions require a field trial.

The registered pivot remains x=8,y=22 when switching strategies. Current width is
the full band; future narrowed-opening/side-infill controls, internal-cutout stage
and old rib controls are hidden. Side-infill area remains TBD. All candidate
changes stay in the browser; cut lists remain the saved design.

## Header and pipe reference

The cavity study now uses an elbow from the vertical riser into a left-running
horizontal pipe. Its top tangent reuses the earlier approximate 1″ full-opening
top gap, provisionally applied to the current panel top. The pipe profile, depth,
bend radius and continuation inside the left wall remain schematic.

The left backer stops below the pipe crossing. A separate header above it overlaps
the panel top and extends behind existing drywall; it ends at the right-stud side.
The header supports the top-left corner, while the right stud supports the
right corner. Stock sections/gaps and fastener positions are proposed study values,
not verified construction details. Hide repair boards to inspect this arrangement.
See the [backing study](../projects/garage-wall/repair-plan.md#upper-pipe-and-backing-study).

Use **Show notes in 3D view** to hide/show all scene labels. The setting survives
model rebuilds and tab switches during the session, without changing the canonical
project or hiding the actual model.

## Deferred reinforcement and side backing

The previous offset panel-rib study is superseded for the rectangular repair;
its controls and drawing rows are absent. Historical L and single-panel records
remain supported. Later permanent access may trim top/bottom and add left/right
backing plus small side pieces; those supports and dimensions are still to design.

## Geometry and evidence

Coordinates follow the workbench: inches, x right, y up, z toward the garage.
Finished drywall face is z=0; the stud/valve reference plane is z=-0.625 in;
cavity depth reference is z=-4.1875 in. The right pipe's NEAREST
tangent plane is z=+3.875 in: the reported 4.5 in clear gap starts at the stud
face z=-0.625 in. Center depth equals this near plane plus the assumed fitting
radius; with the illustrative 2 in radius it is z=+5.875 in. The farthest face
is then z=+7.875 in. Changing the radius preserves the measured gap. Full shape
and actual fitting diameter are unmeasured.
The block wall is **perpendicular on the right**, not behind the cavity. The
rear dotted rectangle is a cavity-depth datum, not a specified rear wall.

The model includes the following visible working assumptions:

| Feature | Treatment |
| --- | --- |
| Stem-pivot X | x=8 in from confirmed 3 in valve-to-stud side offset and 1½ in landing; provisional panel datum, editable for study |
| Handle Z | Initially the reported stud/valve plane; adjustable reference, not surveyed handle depth |
| Valve/copper profiles | Schematic diameters, body size and pipe depth/routing; 1/2 in nominal valve marking is not an OD survey |
| Stud/footer | Confirmed 1½ in panel landing places stud side at x=11; landing is owner-reported. Reported support locations; 1.5 × 3.5 in stud section and 1.5 in footer height are illustrative |
| Reported top/left backing | Reported 1 × 3.5 in section; 35/11 in cuts, dry-fitted without pipe contact; fastening and bottom datum unverified |
| Sink | Reported 2.25 in gap from the old pre-cutback hole; 10 × 25 × 9 in context proxy |
| Right pipe | Assumed X=10 in, radius 1.55 in, 2 in coupling radius at valve height; nearest tangent constrained to reported z; fitting radius editable |
| Corner masonry | Perpendicular context proxy; thickness and extents are not surveyed |
| Cover | Optional browser example only; canonical material, overlap and attachments remain TBD |
| Repair boards | Two simple rectangles; no side infill or internal cutout now; cover/support fit still requires trial |
| Exposed screw heads | Illustrative symbols on each board/cover; no fastening plan or BOM quantity inferred |

The screen can say that the idealized radial lever stays within or crosses a
candidate rectangle **at the assumed registration**. This is not the core
workbench's `preliminary_fit`: it excludes actual handle width/shape, hand/tool
space, complete obstacle solids and depth-dependent motion. No 3D collision
approval or ergonomic suitability is claimed. Garage/laundry separation and
cover details remain unresolved; existing dryness/no-leak and bare-wall clash
resolution evidence are retained.

## Validation

Twelve synthetic JS cases cover motion/depth datums, historical strategies,
registered pivot preservation, current rectangle/band quantities, absent side pieces
and a cover stopping at the right boundary. Playwright checks WebGL rendering,
valve motion, board/cover visibility and removal, notes toggle, mobile layout,
canonical/candidate isolation, true-size panel/backing tables, nine-drawing download
hashes and stale rejection.

Core checks verify geometry, deferred unknown dimensions, actual/cardboard cover
sizes, simple audited DXF contours, deterministic packages and historical IFC
profiles/voids. Physical hand fit, support details, materials and installation
remain outstanding. See [executed validation](../docs/validation.md).
