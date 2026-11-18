# Garage repair in Three.js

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
their nominal drywall outlines, later side infill, initial/later materials,
CSV downloads, printing and a drawing ZIP download. Model candidates update
only the separately labeled unsaved estimate. Switching tabs preserves the
model state; keyboard arrows/Home/End navigate tabs. Wide tables scroll within
the page on mobile.

The current field opening height/elevation and cover overlap remain unset.
Drywall cut sizes therefore remain TBD where those inputs are needed. The
saved `mockup_study` supplies the accepted provisional 8 in high opening at
14 in above the bottom and 1 in cover overlap for the cardboard study. Known
canonical measurements take precedence as the project develops.

Cardboard-only tape margins add 1 in on both sides and the outer top/bottom
edge of each repair panel, leaving the access-facing edge unchanged. The
provisional blanks are **11 × 15 in lower**, **11 × 14 in upper**, and
**11 × 10 in cover**. Nominal drywall outlines stay 9 × 14 and 9 × 13 in.
No extra tape allowance is added to the cover or actual drywall cut list.

`prepare:data` also invokes `workbench package-cuts` with the enclosure pilot's
existing `.venv/bin/python`. Override the runtime with
`WORKBENCH_DRAWING_PYTHON=/path/to/python` if needed. It needs the existing
enclosure dependencies (`ezdxf` and IfcOpenShell); no new dependency installation
was needed here. The standard-library report command remains independent of
the optional drawing runtime. Missing runtimes leave package download unavailable;
generation errors fail the build and remove any previous archive.

Packages reuse `fluidstack-change-auditor/enclosure/drawings.py:Sheet` and include
inch DXFs at 1:1 model-space size, SVG review sheets, cut-list/BOM CSVs, the
source project, cut-list JSON and a SHA-256 manifest. The two repair-template
drawings have `W-CUT` outer contours and `W-DRYWALL-MARK` inner outlines. Unknown
drywall parts are omitted from drawings and explicitly listed in the manifest.
SVG page scaling is for review, not a full-size paper template. No sheet nesting,
kerf/waste allowance, purchase count or external CAD round trip is claimed.

The ZIP is offered only when its metadata revision/source hash matches the
displayed report. Archive hash and each member hash permit verification. A static
build includes the package; serving it requires no Python backend.

## What to explore

- Orbit, zoom and pan; select front, side or perspective views.
- Move the handle from open/down (6 o'clock) clockwise to closed/left (9 o'clock).
- Show its 3.5 in radial travel independently of hand/tool clearance.
- Enable a candidate opening; edit width, height, offsets and cover overlap.
- Show rectangular upper/lower repair boards; hide them to inspect the cavity.
- Show the full-width temporary cover and study outward removal with the pull slider.
- Preview later side infill independently; its width/offset do not affect initial boards or cover.
- Compare initial board/cover blanks and separate later infill area.
- Toggle context, edit assumed stem X/handle Z, and adjust assumed fitting radius.

The default view is the existing hole, approximated as a rectangle aligned to
the right stud. Initial browser defaults are an 8 in high full-width opening,
14 in above the bottom, with 1 in cover overlap. Later infill defaults leave a
7 in opening at x=1 in. These are **illustrative settings**, not field cuts.
Turning candidate mode off returns quantities to TBD. All settings are local
and never write back to canonical JSON.

The owner-selected initial stage has two **plain rectangular** detachable
repair boards above/below the access band, without side returns or notches.
A third temporary full-width cover attaches to the existing right stud and the
same left backer used by the repair boards. Side infill follows later,
potentially from suitable scraps; no offcut stock or recovery yield is assumed.
Exposed screw heads are illustrative symbols, not selected locations, spacing,
counts, lengths or a verified support detail. Finishing and permanent access
are deferred.

For the illustrative 8 in high opening, initial blanks are 9 × 14 in and
9 × 13 in; the cover with 1 in overlap is 11 × 10 in. Initial blanks total
353/144 = 2.4514 ft² before kerf/cutting waste. The illustrative later 7 in
opening needs two 1 × 8 in side pieces, totaling 16/144 = 0.1111 ft².
Three initial pieces do not mean three purchased sheets. The initial access
band stays full width until later infill is previewed. The radial screen uses
the full initial opening, or the narrowed opening when later infill is shown.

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
| Stem-pivot X | Initially x=6 in, equating pipe-center offset to stem position; adjustable and unconfirmed |
| Handle Z | Initially the reported stud/valve plane; adjustable reference, not surveyed handle depth |
| Valve/copper profiles | Schematic diameters, body size and pipe depth/routing; 1/2 in nominal valve marking is not an OD survey |
| Stud/footer | Reported support locations; 1.5 × 3.5 in stud section and 1.5 in footer height are illustrative |
| Proposed top/left backing | Illustrative 0.75 × 2.5 in section; lengths/attachment and cutting detail unselected |
| Sink | Reported 2.25 in gap from current hole; 10 × 25 × 9 in context proxy |
| Right pipe | Assumed X=8 in, radius 1.55 in, 2 in coupling radius at valve height; nearest tangent constrained to reported z; fitting radius editable |
| Corner masonry | Perpendicular context proxy; thickness and extents are not surveyed |
| Cover | Full-width candidate reaching shared left backer and existing right stud; overlap and removal path remain provisional |
| Initial repair boards | Full-width rectangles above/below opening; later side infill is independent |
| Exposed screw heads | Illustrative symbols on each board/cover; no fastening plan or BOM quantity inferred |

The screen can say that the idealized radial lever stays within or crosses a
candidate rectangle **at the assumed registration**. This is not the core
workbench's `preliminary_fit`: it excludes actual handle width/shape, hand/tool
space, complete obstacle solids and depth-dependent motion. No 3D collision
approval or ergonomic suitability is claimed. Garage/laundry separation and
cover details remain unresolved; existing dryness/no-leak and bare-wall clash
resolution evidence are retained.

## Validation

Domain tests cover datum conversions, clockwise endpoints, the nearest-tangent
pipe registration with radius changes, initial board/cover versus later infill
areas, independence from future opening width, rectangular board footprints,
invalid candidates and radial checks for each displayed stage. Inputs are
synthetic and independent of the live field record.

Playwright checks real WebGL rendering, handle/camera controls, board hide,
later-infill preview, initial versus later quantities, cover removal, radius
adjustment preserving the measured gap, mobile layout, no page errors and
unchanged canonical JSON. Generated screenshots/traces are ignored. The executed
validation record lives in [`../docs/validation.md`](../docs/validation.md).
It also checks saved-cut/candidate isolation, cardboard edge allowances, BOM
relocation, tab keyboard navigation, the downloaded ZIP's hash, stale-package
rejection and mobile cut-list layout. Core tests audit DXF units/contours/mark
offsets/dimensions, SVG parsing, package/member hashes and deterministic archives.
