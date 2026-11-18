# Preliminary model and takeoff — Garage wall repair and valve access

Revision 28 · source SHA-256 `4cc880da0d5d4169a16919f5e90d3167fe6c7a54f74fc3b5fd9009e49b400df5`

[Repair envelope drawing](layout.svg) · [Detailed BOM](bom.csv) · [Project summary](summary.md)

This planning stage uses the outer repair boundary before the retained access opening is chosen. It does not require invented opening dimensions. Dimensions retain their measured/proposed provenance in the project record.

## Initial repair stage

Two rectangular detachable boards above and below the full-width provisional opening; no side returns or notches in the initial boards. Add separate side infill later, potentially from suitable initial-repair offcuts. Third temporary cover spans the full opening and attaches to the existing right stud and shared left backer. Leave screw heads exposed; tape, compound, paint and permanent access are deferred. Initial opening height/elevation, cover overlap and actual fastener detail remain unselected. Future opening width/left offset do not determine the initial boards or cover. Three initial cut pieces do not mean three purchased sheets.

Source: Owner staging decision, 2026-11-18: initial repair uses two drywall boards meeting around a preliminary access opening, with exposed screw heads so both boards can be detached and modified. A third temporary screwed-on drywall panel covers the opening and is removable for shutoff access. No finishing now; develop the permanent access solution after the wall is repaired. This is a plan, not reported installation, an opening-size selection, stock inventory or actual work time. Owner correction and tangent-plane confirmation, 2026-11-18: initial repair boards do not incorporate the sides of the rough opening. Use rectangular boards above and below a full-width preliminary opening; add side infill later, possibly using suitable initial-repair scraps. The 4.5 inch measurement is a clear gap from exposed stud face to the NEAREST tangential plane of the right pipe at its widest fitting, not to its farthest face. Temporary cover attaches to the existing right stud and shares the repair-board backer on the left. No new dimensions, physical installation, verified offcut stock or actual time reported.

The BOM's fixed-area basis is the two initial rectangular repair boards. Later side infill is a separate area line and may reuse suitable offcuts; no offcut stock is assumed. The cover spans the full initial opening, using the shared left backer and existing right stud. Canonical cut sizes remain unset until opening height/elevation and cover overlap are chosen. Future opening width/left offset can remain unknown during the initial repair.

Envelope status: **proposed**.

| Planning quantity | Value | Meaning |
| --- | --- | --- |
| Outer repair boundary | 9 × 35 in | Full repair, not access opening |
| Existing board thickness | 0.625 in | Board type/layers remain separate facts |
| Gross area per modeled layer | 2.1875 ft² | Before subtracting access or adding separate cover |
| Outer perimeter | 88 in | Reference length, not a tape or backing order |

| Edge | Reference run (in) |
| --- | --- |
| Top | 9 |
| Bottom | 9 |
| Left | 35 |
| Right | 35 |

Edge runs do not include backing end extensions, intersections, cuts, waste or stock selection. Existing supports and access-cover supports need their own detail.

## Existing handle motion

[Handle reach drawing](handle-study.svg): 3.5 in from pivot; open at 6 o'clock, closed at 9 o'clock; clockwise closing through 90 degrees.

Idealized straight radial lever reach only. No handle width/shape, hand/tool clearance, wall-plane/depth registration, obstruction survey or opening fit is inferred. These bounds are not a clearance-inclusive access envelope.

## Quantities that depend on the access layout

With repair width W and height H, initial full-width opening height h, future narrowed opening width w, and cover overlap o (all in inches):

- Initial upper/lower boards: W × (H − h) / 144 ft². Both blanks are rectangles.
- Initial full-width cover: (W + 2o) × (h + 2o) / 144 ft².
- Later side infill: (W − w) × h / 144 ft²; track separately and reuse suitable offcuts if available.
- Initial board + cover area: [W × (H − h) + (W + 2o) × (h + 2o)] / 144 ft².

Initial quantities do not require selecting the future opening width. The cover extends across the full initial gap to the shared left backer and existing right stud; overlap and fastener landings need their own detail. Blank area excludes kerf and cutting waste. No offcut yield, purchase-sheet count or successful physical access trial is assumed.

## Next decisions

- Reuse recorded adjacency/layers; resolve remaining board/repair detail and usable stock.
- Choose and physically trial an access opening and cover with usable valve operation.
- Detail backing, safe fastener locations and repeatable panel removal.
- Carry baseline plumbing/condition evidence forward; record changes and the installed access trial.

Sheet/offcut purchases, backing stock cuts, screws and finish quantities remain unknown until those decisions and inventory support them. No waste percentage, fastener spacing, construction approval or successful access fit is inferred.
