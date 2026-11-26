# Validation record

November 15, 2026. Code behavior is verified against synthetic measurements;
the owner's quick site measurements are recorded as reported; repair and access
suitability remain unverified.

## Executed

November 26 engineering package review extension:

- Added `review-package`, `propose-review-change`, `apply-review-change` and
  `review-demo`. Rules separately evaluate package hashes/references, revision
  currency, supported CSV dimensions, actual rectangular drywall DXF contours
  and existing field issues/access uncertainty. CAD audit fixes are not silently
  accepted. Unsupported parts are explicit; absent CAD support returns unknown.
- The frozen personal residential source is revision 49 at commit `62a72ec`.
  Its byte hash is
  `bf2081dd9cd68a3942cdaaf6a7cdbfbd01502179b88ae0860747af10647d7b0c`.
  The live project remains byte-identical. Demonstration mutations change a
  proposed height 38 → 39 → 38.5 inches, producing top-board heights 13.75 →
  14.75 → 14.25 inches. No new measurement, field work or owner approval is
  inferred from the scripted demonstration reviewer.
- Clean/corrected cases have 7 passes, 0 failures, 8 unknowns and 10 checks not
  applicable. CSV and DXF cases each have one semantic failure despite valid
  artifact hashes. Stale and hash-error cases each have one failure; five
  dependent checks abstain, giving 13 unknowns. Existing field holds remain.
- All **86 Python tests** passed with the drawing runtime, including **19 new
  review tests**. Coverage includes rehashed semantic defects, stale inputs,
  duplicate/missing references, non-finite values, tolerance boundaries,
  translated versus invalid contours, unsafe ZIPs, separate-process determinism,
  stale/tampered requests, explicit acceptance, CLI exit/collision behavior,
  pre-save/post-save failures and bundle hashes. Ruff passed.
- JavaScript model checks and the production build passed. The existing large
  bundle advisory remains. **Six Chromium checks** passed after extending the
  tab keyboard expectation for the new third tab and distinguishing drywall
  from cardboard part IDs. New browser cases exercise saved-package evidence,
  the synthetic discrepancy, canonical 3D part bounds, corrected project/report/
  archive identity, retained field unknowns, downloads and mobile overflow.
- The standard-library Python run also passed: 86 cases with 31 optional CAD
  cases skipped. Preparation clears old review artifacts before generation;
  a completed review with findings remains displayable instead of blocking the
  browser build. Invalid inputs/runtime failures still fail preparation.
- A clean source-directory reproduction passed at
  `/tmp/stir-fry-repro-4nyxfw6a/pilots/project-workbench`, using the existing
  pinned CAD environment and copied workbench plus sibling `enclosure`, `engine`
  and `scripts` source. It generated all cases and a corrected package without
  prior build files/history. This verifies source/output reproduction; no fresh
  dependency installation is claimed.
- [Owner walkthrough and commands](review-workflow.md) are ready. Owner feedback,
  external operator evaluation and measured time savings remain open. The
  browser is read-only; CLI edits retain single-writer and partial-operation
  recovery limitations. Full package regeneration is implemented. Selective
  generation, general PDF/DXF ingestion, BCF interchange and evaluated agent
  tools remain future scope. No new native Autodesk/Bonsai validation was run.

November 26 repair-board order, revision 49:

- Owner reports three Home Depot USG 141125 panels ordered, expected November 27.
  Recorded ⅝-inch Type X, 23⅝-inch square stock and ordered count 3. The required
  stock allowance is now three repair panels rather than one full sheet. Receipt,
  on-hand/consumed counts and paid total remain unknown; availability stays pending.
- Updated procurement notes, purchase CSV and provisional November 27 receipt
  scope. Delivery timing does not establish morning availability or installation.
  Measurements, repair geometry and actual-time records are unchanged. The
  coverage-height/datum hold before final cuts remains open.
- Regenerated baseline and viewer reports and both nine-drawing archives. Checked
  revision/source and archived project agreement, ordered/pending quantities and
  unchanged geometry/actuals. All 67 Python tests passed with the drawing runtime;
  `git diff --check` passed. No new physical fit or delivery inspection is claimed.
- Commit review reran all 67 Python tests, JavaScript model checks, the production
  build and four Chromium checks successfully. Browser checks used the documented
  `/tmp/workbench-playwright` cache and permission to bind the local server port.
  Baseline, viewer and built report/archive hashes match revision 49. Existing
  bundle-size advisory remains; staged whitespace checks passed.

November 26 cut stacked backers and dry fit, revision 48:

- Recorded 35-inch side and 11-inch header cuts with 3.5-inch faces and reported
  1-inch section thickness. The follow-up confirms dry fit, not screw fastening,
  and about 1.375 inches of header exposed BELOW the actual opening top. Both
  fit ahead of piping without contact per owner. Exact purchased/remaining stock,
  consumption and actual time remain unchanged; attachment paths remain open.
- Added a stacked backing layout. Actual cut faces remain independent of future
  coverage-height edits. The viewer rests the header on the side member and uses
  reported exposure against the retained provisional 38-inch coverage top:
  header y=36.625 and side-bottom y=1.625 are derived, not measured datums. The
  full panel includes footer landing; no new hole height is inferred from wood.
- Copper depth moves to a labeled illustrative position behind the backers,
  with connected schematic valve body/stem. Its 0.25-inch drawing gap is an
  assumption, not a measured clearance or screw-tip approval. Pipe profile and
  absolute depth/elevation remain schematic. Earlier pipe-separated layouts stay
  supported for historical records.
- Added an open coverage-height/datum recheck before final board cuts. Viewer,
  package README and panel drawings flag the hold; saved panel dimensions remain
  proposed. Regenerated all reports, nine-drawing archive and purchase references.
- Existing board thickness is rechecked at 5/8 inch. Shiny fibers are recorded as
  an observation; Type X/product identity and wall/cover suitability remain
  unresolved. USG explains glass reinforcement and the difficulty of visual type
  identification; National Gypsum describes product back-stamp identification.
  Neither the observation nor the software claims a rated assembly.
- All 67 Python tests, 13 synthetic JS cases, Ruff, production build and four
  Chromium checks passed. New cases cover reported cuts independent of wall
  height, invalid stacked geometry, derived datum/contact and final-cut warning
  persistence. Browser checks verify stacked placement, reported dimensions,
  thickness, nine-drawing download hashes, mobile layout and candidate isolation.
- Audited the nine actual-project DXFs for units/contours/CAD errors and all
  source/report/archive hashes across baseline/viewer/build. Snapshot comparison
  verified unchanged panel geometry, exact stock/order/consumption counts and
  actuals. Existing bundle-size advisory remains. Fastening, final coverage and
  board/cover assembly details remain field work.

November 26 acquired supplies and independent backing preparation, revisions 46–47:

- Recorded the owner's report that tape, compound, 1¼-inch drywall screws and
  blocking are acquired. Specific availability records and BOM links confirm
  presence without substituting package counts, wood linear feet, product type
  or consumption. The availability-lot minimum is not a receipt quantity.
- Repair-board sourcing moves online. Order placement, product, quantity and
  delivery remain unconfirmed; drywall availability is pending. Partial
  procurement is in progress, not complete. No new installation or actual time
  is recorded; prior measurements and physical geometry remain unchanged.
- Updated the dated proposal to prioritize a one-hour backing fit/attachment
  scope, followed by optional carried procurement detail work. Original estimates
  are retained without claiming accuracy or shopping duration. Backing can be
  installed before board delivery where sound support, seating plane and every
  screw path are verified. Open field issues remain open.
- The field worksheet explains screw-fastened backing against the rear of sound
  existing board, without a compound bed, then later panel attachment and finish.
  General sequence was checked against Lowe's backing-strip repair instructions
  and USG J371 screw/face-paper guidance. These do not certify site attachment.
  Compound/tape finishing remains deferred as requested.
- Regenerated the reports, unchanged nine-drawing geometry package and viewer
  build. Record validation, five inventory tests, ten scheduling tests and build
  passed. Snapshot audit verified four acquired categories, pending boards,
  unchanged exact stock/order/consumption counts, geometry and actuals; current
  source/report/archive hashes and backing-first 120-minute morning matched.
  No engine or viewer interaction behavior changed; browser tests were not rerun.
  Existing bundle-size advisory remains.

November 23 true-size mockups and backing cuts, revision 45:

- Removed every current mockup tape margin at the owner's request. Repair templates
  are now 12.5 x 16.25 and 12.5 x 13.75 inches. The 13.5 x 10 cover example retains
  its design overlap; actual cover overlap remains unset. This does not change
  the physical repair geometry or select a final cover.
- Added opt-in backing rows derived from the saved cavity/backing design, with
  matching cardboard faces: left 2.5 x 35.375 and header 11 x 2.5 inches, with
  proposed 0.75-inch wood thickness checked separately. Unknown backing inputs
  remain unknown. Part cuts are separate from lumber purchase allowances.
- CSV/report, viewer and DXF/SVG package now include backing cuts/templates.
  Zero-margin sheets use a single cut outline without a coincident drywall mark.
  Package has nine drawings: two drywall, five cardboard and two proposed wood.
  Refreshed field/purchase documents and source hashes to revision 45.
- All 65 Python tests passed, including three new cases for model-derived backing
  dimensions, saved-design changes, missing inputs, CSV export and true-size DXF
  contours. The 13 cut/package tests passed again after closing a test CSV reader.
  Ruff, JS geometry tests, production build and all four Chromium checks passed.
  Browser checks cover true-size rows, backing thickness, candidate isolation,
  mobile layout and the nine-drawing package hash. Existing bundle-size advisory
  remains.
- Audited all nine current-project DXFs for inch units and CAD errors, all package
  member/report hashes and matching baseline/viewer/build archives. Revision 44
  comparison confirmed unchanged physical geometry, measurements, BOM, inventory
  and actuals. The two-hour dated proposal is retained. Physical backing/pipe fit,
  final wood cuts, cover details and installation remain unverified; no new work
  or purchase is recorded.

November 22 next mockup and November 23 stock trip, revisions 43–44:

- Added an independent stock-acquisition task and dated 60-minute trip alongside
  the 60-minute template/support/access trial. The dated morning selects both
  without a conditional dependency; unfinished mockup work does not block buying
  stock. Final cuts, installation and permanent access retain their open details.
- Recorded the owner's planned Chester Ace trip and full-sheet transport concern.
  The likely Chester, NJ branch was identified from its official page and the
  prior ZIP; stock/cutting service and vehicle capacity remain unconfirmed. No
  retailer contact or order was made. The store card distinguishes confirmed
  panel cuts, oversized home-trim blanks and transport cuts; an initial rip may
  also need a crosscut. Retained material needs transport too.
- Proposed six stock/package targets: 5/8-inch Type X drywall, shared 1 x 3 backing
  stock, single-layer repair screws, provisional longer cover screws, small-pail
  compound and paper tape for later use. Manufacturer sources support board,
  single-layer screw and compound selections; the cover screw/seating arrangement
  is a planning candidate. Purchasing compound does not advance finishing.
- Prepared the purchase/mockup guide, source-bound purchase CSV, conditional
  store-cut card and dated morning work card. Regenerated the baseline and
  five-drawing DXF/SVG package plus viewer/build data against revision 44.
  The two rectangular board cuts and all three cardboard sizes are unchanged.
- Record validation, 10 scheduling tests, 10 cut/package tests, five inventory
  tests, JS geometry tests and production build passed. The existing bundle-size
  advisory remains. An additional field-snapshot audit compared revision 44 with
  committed revision 42: geometry, measurements, inventory, task completion,
  stock/on-order/consumption counts and actual time are unchanged. It verified
  the independent 120-minute morning, six purchase rows, source hashes, all
  package members and matching baseline/viewer/build archives. No new engine or
  viewer interaction behavior was introduced; browser tests were not rerun for
  this data/document update.
- Physical mockup success, final support/fastener paths, cover dimensions and
  wall/cover assembly suitability remain unverified. No new purchase, installed
  work or actual duration is inferred from the plan.

November 22 commit preparation:

- Expanded the existing workbench scope in the repository commit policy, with
  boundaries for reusable code, coupled viewer/field snapshots, historical pricing
  and deliberate generated evidence. Kept dependencies, environments and captures
  excluded from commits. Temporary office-document editing locks are ignored;
  no active workbook lock is committed or removed.
- All 62 Python tests passed with CAD/IFC, both in the working tree and an isolated
  copy of the staged engine tree. Ruff passed for workbench, tests and pricing tools.
  Twelve JS geometry cases, all four Chromium checks and the production build
  passed. Reviewed the staged viewer and removed stale notch wording from its
  rectangular cut-list tab; production build passed again after that copy cleanup.
- Regenerated revision 42 reports and the five-drawing archive in a temporary
  directory; byte comparisons and source/archive/member hashes matched the saved
  baseline, generated viewer data and static build. No field revision or physical
  completion status was advanced during commit preparation.
- Verified historical workbook/quote hashes, 90 offer rows with 79 prices, five
  worksheets and cached default subtotals. The builder rejects the newer current
  project as expected. The original November 19 project was not reconstructed and
  the workbook was not repriced; those remain historical artifacts.
- Existing production bundle-size advisory remains. Real support/fastener fit,
  cover overlap, materials and access ergonomics remain unverified.

November 21 rectangular panels and full-band cover, revision 42:

- Recorded the owner's rejection of the central cutout and narrow side rails.
  Two rectangles now frame an 8-inch-high full-width band, with no side pieces.
  At the retained provisional 16.25-inch bottom offset, lower/upper cuts are
  12.5 x 16.25 and 12.5 x 13.75 inches; net area is 375/144 ft². Clear access is
  11 x 8 inches to the right stud side. Straight shop-cut band edges are requested.
- Temporary cover uses the shared left backer and existing right stud, with its
  right edge ending at the repair/block-wall boundary. Example left/top/bottom
  overlap of 1 inch gives 13.5 x 10 inches. Actual overlap remains unknown; no
  actual drywall cover drawing/area or selected fastening detail is inferred.
- Added explicit staged flags for the right cover boundary and deferred future
  side dimensions. The older staged behavior remains compatible without these
  flags. Future opening/side widths, heights, areas and backing quantities are
  unknown because permanent access may trim current top/bottom edges. Restored
  the later side-infill task after permanent access design. Superseded ribs and
  central-cut/handling-brace issues do not block the new rectangle layout.
- Viewer defaults to two rectangles, hides unsupported current-phase controls
  and retains registered pivot x=8,y=22 and context when switching strategies.
  Cover study reaches x=12.5, the current right edge. Canonical cuts remain
  separate from candidate edits. Package has two drywall rectangles and three
  cardboard studies; actual cover/future side pieces are explicitly omitted.
- All 62 Python tests passed with existing CAD/IFC runtime. Two added cases check
  unknown cover/side sizes, clear band, net area, cover-to-boundary geometry and
  five audited simple DXF contours with no inner cutout/guide layers. Twelve JS
  geometry cases, Ruff and production build passed. The existing bundle-size
  advisory remains. All four Chromium checks passed, including mobile layout,
  valve/board/cover interaction, notes, canonical isolation and package hashes.
  Front-view open-band and covered screenshots were inspected.
- Physical support/fastener fit, cover dimensions, material/assembly suitability,
  valve/grip access and installation remain unverified. The next template/support
  trial remains about one hour plus a separate optional inventory hour. No new
  field time, purchase or construction completion recorded.

November 21 single-panel and installation alternatives, revision 41:

- Replaced the canonical two-L split with one 12.5 x 38 inch handling blank and
  one installed plate containing the true 8 x 8 void. Opening/valve registration,
  perimeter backing and net area remain unchanged. Gross blank area is 475/144 ft²,
  net is 411/144 ft². No sheet count, physical fit or completed installation inferred.
- Drywall drawings use the intact exterior as W-CUT, finished opening as
  W-ACCESS-MARK and proposed 7.875-inch guide as W-AFTER-CUT for the conditional
  attach-then-cut sequence. Rasp allowance is 0.0625 inch per edge, proposed rather
  than a measured tolerance. Cardboard cuts the final-size void and adds exterior
  tape margins only. Six dimensions locate the opening and blank on each sheet.
- Recorded the owner's floor-cut/temporary-cover handling alternative. Cover
  dimensions, attachment and reinforcing capacity remain unresolved; no brace
  attachment geometry or hardware quantity is invented. Intact-board valve seating,
  protected cutting paths and controlled waste removal are explicit open questions.
  The old internal-corner-seam issue is resolved by the new geometry, not by a
  strength or finished-wall crack-resistance test. Optional ribs now belong to one
  panel, with physical clearance and attachment still unverified.
- All 60 Python tests passed with the existing CAD/IFC runtime. Five new cases
  cover plate/void coverage and net area, gross blank and template margins,
  allowance/unknown/invalid geometry, distinct DXF cut/mark layers and actual IFC
  void tessellation/volume. Ruff, eleven JS geometry cases and production build
  passed. The existing large-bundle advisory remains.
- All four Chromium checks passed: one WebGL board with a void, intact-blank marks
  toggle, motion, backing/ribs, annotations, canonical/candidate isolation, mobile
  layout, four-drawing download hash and stale-package rejection. The front-view
  screenshot was inspected. No field strength, clearance or ergonomics test was
  performed. Current fit/sequence work remains a provisional one-hour scope.

November 21 offset L-panel stiffeners, revision 40:

- Recorded the owner's wish to stiffen the removable panels away from notch
  corners while preserving future enlargement. Proposed one horizontal rib on
  each panel, 1 inch above/below the opening; the buffer is vertical only, and
  future opening dimensions remain undecided. Candidate stock is two 9.25 x 1.5
  x 0.375 inch strips, ending short of the perimeter backer and right stud.
- Added sourced configuration, validation and Python/JS placement helpers. The
  helpers keep ribs on separate panels, reject excessive thickness/band conflicts,
  and preserve unknown dimensions without emitting invented stock cuts. Positive
  modeled riser separation is a geometry check, not real measured clearance.
  Adhesive thickness, attachment and any fastener projection remain unresolved.
- Viewer shows purple ribs with a visibility toggle, editable setback and dashed
  vertical buffer. Candidate changes do not alter canonical cuts. BOM records
  two proposed strips and unresolved attachment materials; cut list/ZIP include
  two candidate stiffener drawings alongside the four existing notch studies.
  Neither drywall area nor opening size changed; no purchase is recorded.
- Consulted USG/CGC's Sheetrock installation guide (official PDF, checked November
  21) on joint placement at opening corners. Recorded a later finishing review of
  the existing seam ends. The rib detail is an untested flex-reduction candidate,
  not manufacturer-approved reinforcement or verified crack prevention.
- All 55 Python tests passed with CAD/IFC, including three new cases for separate
  panel ownership/buffers, invalid/unknown fits and audited candidate DXF cuts.
  Initial exact floating-point assertions were corrected to use numeric tolerance.
  Expanded JS geometry checks, Ruff, production build and all four Chromium checks
  passed. Browser checks include rib visibility, changing the setback, six-drawing
  download, candidate/canonical isolation, mobile layout and the notes toggle.
  The cavity screenshot was inspected with boards and annotations hidden.
- Physical attachment strength, reduction of cracking, real pipe clearance and
  suitability within the final wall/access assembly remain unverified. No added
  field duration or completion of a physical stiffener trial is inferred.

November 21 upper elbow, shortened backing and notes toggle, revision 39:

- Modeled the vertical riser turning left through an elbow into the wall. The
  earlier approximate 1-inch top-tangent gap is explicitly reused on the provisional
  panel-top reference; diameter, bend radius, depth and left continuation are study
  assumptions. No new pipe survey or installed framing is inferred.
- Shortened the left strip below the crossing and added a solid flat header above
  it, extending behind existing board and overlapping the panel top. The header
  ends at the stud side, with the existing right stud supporting the right corner.
  Current model gaps and sections remain provisional and are qualified in the BOM
  and repair plan; they do not establish stock cuts or verified screw clearances.
- Added **Show notes in 3D view**, hiding all floating labels while preserving
  geometry and controls. Its state survives geometry rebuilds and tab switches
  within the session. No persisted project change is made by this checkbox.
- All 52 Python tests, ten viewer geometry cases, Ruff, production build and all
  four Chromium checks passed. Checks cover valid/invalid backing parameters,
  pipe/backer/header separation and top overlap, visible WebGL geometry, notes
  hide/show across rebuilds, mobile layout and unchanged canonical cut lists.
  The cavity screenshot with boards/notes hidden was inspected.
- Revision 39 report, viewer data and four-drawing package sources/hashes agree.
  The L-panel cuts and 8-inch access target are unchanged; physical fit, header
  attachment and final fastener locations/lengths remain outstanding.

November 21 post-rasp L-panel design, revisions 36–38:

- Recorded rasping complete and tool availability confirmed by use. Coverage is
  a provisional 12.5 x 38 inch footprint, including the stud/footer and right edge
  against the perpendicular block wall. Replaced the rectangular access band and
  later infill route with two L-shaped boards around an 8 x 8 inch opening.
- Owner clarified the 19.5-inch measurement ends at the down handle tip, and the
  panel overlaps the stud side face by 1.5 inches. Derived pivot is x=8, y=22,
  using the current opening top as the provisional panel-top reference. Proposed
  opening x=2.25, y=16.25 balances the 3.5-inch ideal lever reach with 2.25-inch
  margins. Physical knuckle comfort, support and top-reference registration remain
  unverified. The old horizontal pipe elevation is not mapped onto the new outline.
- Net area is 411/144 ft². Blank bounds are 12.5 x 24.25 and 12.5 x 21.75 inches,
  each with a 10.25 x 8 inch corner notch; their total area is 575/144 ft² before
  nesting/waste. Final access cover remains TBD; no cover drawing is emitted.
- Added reusable L polygons, placement-independent net takeoff, cut-list outline/
  notch fields, DXF/SVG polygons with notch dimensions and IFC arbitrary profiles.
  Historical rectangle-band cases remain supported. The viewer defaults to the
  L study; editable settings do not change canonical cuts. Example cover geometry
  is labeled hypothetical and does not invent a stud/backer fastening detail.
- All 51 Python tests passed with CAD/IFC. Six L-panel tests include exhaustive
  interior coverage without overlap, preserved voids, blank versus net area,
  conservative unknown placement, invalid legs/stud intrusion, audited DXFs and
  IFC tessellation/volume. Ruff and nine viewer geometry cases passed.
- Production build and all four Chromium checks passed on revision 37, covering
  two extruded panels, 8-inch access, pending cover, invalid candidates, mobile
  layout, immutable canonical cut lists and four revision-bound notch drawings.
  Screenshots were inspected. Revision 38 changes work-card wording only;
  final data and packages are regenerated from that revision.
  Desktop/mobile checks also passed again after final reference-label and
  hypothetical-cover wording updates; revision 38 report/viewer/package hashes
  and the 120-minute morning proposal were checked for consistency.
- No installed drywall/header, final cover, physical hand trial, purchased-sheet
  count or new elapsed effort is inferred. Next scope is a one-hour field trial,
  followed by the remaining inventory scope within the two-hour morning target.

November 21 field cutback and inventory, revisions 34–35:

- Recorded owner-reported initial cutback as complete; resolved the damaged-board
  issue. Geometry, header/backing and installation remain open. Earlier edge
  observations are pre-cutback references; final dimensions await rasping.
- Added 38 partial inventory records: 26 confirmed, three pending, five explicitly
  absent and four unaudited. Ownership, purchase and use evidence are distinct.
  Minimum counts do not become exact counts. Revision 35 preserves the unverified
  upgraded-filter count as null. Physical ratings, parts and stock remain unverified.
- Added inventory validation, capabilities, Markdown/CSV exports, linked BOM reviews,
  viewer links and inventory in drawing packages. Numeric stock/buy calculations
  retain unknown consumption, stock and orders instead of guessing zero.
- Recorded 20 demolition minutes without an invented work date or plan estimate.
  Dated unplanned work consumes that day's budget; undated work contributes only
  to total actuals. Next conditional scopes are rasp acquisition and remeasurement,
  60 minutes each. No estimate accuracy or complete setup/shopping time is inferred.
- All 45 Python tests passed with CAD/IFC; system Python passed with four optional
  cases skipped. Five new inventory cases exercise count/ownership distinctions,
  invalid evidence/references, unchanged buy counts, CSV safety and undated actuals.
  All eight drawing cases passed again after inventory-manifest assertions were added.
- Ruff, eight viewer geometry cases, production build and all four Chromium checks
  passed. Browser assertions include the pending-survey label, 24-inch straightedge,
  unverified HEPA specification, pending rasp and inventory CSV. Browser behavior was
  exercised on revision 34; revision 35 only adjusts the unverified filter count.
  Generated data/package were refreshed to revision 35.
- November 19 prices/workbook remain historical. No paid prices or receipts were
  inferred. The old shopping checklist points to the current inventory audit.

November 19 provisional online price workbook, revision 33:

- Collected 79 prices in 90 retailer/item slots from Home Depot, Lowe's and Ace
  product/category pages and retailer search-index excerpts. Thirty comparison
  rows map to all 28 cleanup BOM entries, splitting the layout kit into three
  components. Eleven unresolved slots remain blank. Retailer URLs, retrieval
  date, crawl context, model, package, seller channel and substitutions are kept
  in `pricing/online-quotes.json`, the quote CSV and workbook Offers sheet.
- ZIP 08854 was owner-supplied. Local store price/stock was not confirmed; this
  limitation is explicit on the workbook summary and each offer. Three selected
  prices were also visible on opened product pages. Indexed price conflicts,
  sale/reference prices and marketplace offers are noted; credit-card offers,
  bulk-only discounts and invented missing prices are excluded.
- Generated five-sheet XLSX with blue inventory/scenario inputs, whole-package
  rounding, retailer/selected subtotals, missing-price counts, filtered buy list,
  source hyperlinks, group chart and the original unknown-inventory BOM snapshot.
  Default 20-row replacement scenario assumes included inventory is missing:
  HD $231.20, Lowe's $300.56, Ace $261.19, mixed lowest listings $193.42.
  These are candidate baskets before tax/shipping/travel; vacuum acquisition,
  conditional PPE, wardrobe, scrap protection and optional tools are excluded
  by default, without claiming their needs resolved or rent/borrow costs zero.
- Offline builder uses temporary XlsxWriter 3.3.1; core dependencies are
  unchanged. openpyxl 3.1.5 inspected formulas, cached values, hyperlinks and
  metadata. Ruff passed; all four stale/invalid quote-source cases were rejected
  (negative price, wrong retailer domain, missing slot, stale project hash).
- Headless LibreOffice recalculation matched all four default subtotals, with
  no formula errors. Six independently edited scenarios passed: all included
  items owned, three lights requiring two full two-packs, selected unavailable
  price, included borrow/rent vacuum, skipped item and retailer switch. Cached
  missing-price and borrow defaults were additionally checked. No macros or
  external workbook links are present; HTTP retailer hyperlinks are intentional.
- A second offline build produced byte-identical XLSX bytes. Workbook/quote
  hashes and 90 slots/28 original BOM rows/blank ownership inputs were checked.
  The rendered summary page was inspected. Native Excel/Google Sheets round
  trips and live local checkout/stock verification remain unperformed.
- Associated the workbook with the project and shopping entries. Regenerated
  reports, drawing package and viewer snapshot; the production build passed
  with the existing Three.js size advisory. Dimensions, actual inventory,
  schedule and time log are preserved. No purchases or physical work inferred.
  Earlier core/JS/browser suites were not repeated for this standalone workbook
  and source-data update; its generation/recalculation checks are recorded here.

November 19 controlled-cleanup shopping, revision 32:

- Added a source-bound Markdown shopping checklist and CSV inventory worksheet,
  registered as an associated project document. The same 28 core/conditional
  PPE, containment/cleanup and tool entries are in the canonical BOM. Proposed
  targets describe availability for one worker, not actual purchases. On-hand,
  ordered, consumed and exact buy/borrow counts remain unknown; conditional
  entries have no numeric required quantity. Vacuum acquisition includes
  checking/borrowing/renting before buying.
- Checked primary EPA DIY lead-safe guidance, EPA drywall/asbestos guidance,
  CPSC asbestos-in-the-home guidance and NIOSH respirator/filter guidance on
  November 19. Paint/material history remains unrecorded; conditional notes
  distinguish ordinary cleanup equipment from asbestos assessment/removal.
  Pack/roll counts and hand-tool choices are explicit planning judgments,
  not agency-specified quantities or established hazardous-material procedures.
- Added a separate cleanup-preparation task and 60-minute inventory/staging
  plan with no final-layout dependency. The next undated proposal selects it
  before the existing 60-minute cutback/header confirmation; original plans,
  estimates, time log and physical completion states are retained.
- Targeted assertions passed: 28 CSV targets/IDs match canonical BOM, all
  inventory and buy quantities stay unknown, source revision/hash matches,
  conditional quantities remain unset, dimensions/cut sizes and time log are
  unchanged, and the morning proposal totals 120 minutes. Project validation,
  baseline report/package generation, report artifact hashes and identical
  baseline/viewer ZIPs passed.
- Production build passed with the existing Three.js size advisory. This is a
  data/document update; no Python or browser implementation changed. Earlier
  40-core/eight-JS/four-browser records below were not rerun for this list.
  No purchase, cleanup, demolition, installation or actual duration is claimed.

November 19 top-header addition, revisions 30–31:

- Added one planned horizontal top header backer as a separate manual BOM line;
  the former combined backing line now describes the shared left backer only.
  Header stock dimensions, inventory, attachments and quantity to buy remain
  unknown. Its purpose is drywall backing; no load-bearing function is assigned.
- Recorded the owner's approximately 1 in vertical offset to the horizontal
  pipe TOP tangent, then explicit clarification that the reference is the full
  CURRENT 35 in repair-hole top. Approximate tangent elevation is y=34 above
  current bottom. Depth, diameter, span and centerline remain unmeasured.
- Added an open header/pipe-clearance issue linked to layout/patch, field-note
  prompts for pipe depth and actual header/end-landing space, and the same
  60-minute follow-up scope. Any upward cutback is unsized. Targeted assertions
  verify unchanged design dimensions/cardboard sizes/time log, original study
  completion state, one header requirement and 120-minute morning proposal.
- The viewer shows a pipe-tangent elevation projection and a header reference
  marked size/position TBD, replacing the arbitrary top backing solid. Current
  hole height now anchors valve/pipe elevations independently of future repair
  cutback height. Eight JS tests passed, including a synthetic upward extension
  that leaves pipe tangent y=34 and valve pivot y=19, and rejection of an
  unconfirmed pipe reference as a located elevation.
- Four Chromium checks passed, including the y=34 pipe reference and the
  separate header BOM line, existing desktop/mobile behavior and package hashes.
  The updated front-view screenshot was inspected.
- Project validation, report/package regeneration, matching baseline/viewer
  ZIPs, source/member report hashes and production build passed. The existing
  Three.js size advisory remains. No header stock drawing or new cut dimension
  is supplied while the support/cutback detail remains unselected. Core Python
  behavior is unchanged; its previous 40-test record below remains applicable
  and was not rerun for this data/viewer update.

November 19 mock-up feedback, revision 29:

- Recorded the owner's performed study, 2.5 in left cleanup from the current
  ragged edge, about 12 in total panel width including stud, and comfortable
  approximately 10 in opening height pending double-check. Damage type/extent,
  final supported cut width, opening elevation and cover overlap remain open.
- The completed study plan retains its original 60-minute estimate; actual
  minutes remain unreported and the time log is unchanged. Survey/layout and
  installed-board/cover trial remain incomplete. The next provisional morning
  selects 60-minute boundary/driver confirmation and optional 60-minute inventory.
- Added sourced `right_stud_landing` to distinguish panel width from clear
  opening width. Current 1 in is proposed arithmetic, not a measured landing.
  Boards span 12 in; clear opening spans 11 in in the study. The viewer keeps the
  current hole and sink tied to the stud side, so the new left line is x=0,
  old left edge x=2.5 and adjacent sink edge x=0.25. Pipe near-depth is unchanged.
- Added per-edge cardboard allowances with a backward-compatible scalar
  fallback. Current right allowance is zero; left and outer top/bottom remain
  1 in. At provisional y=14, h=10 and overlap=1, cardboard blanks are 13x15,
  13x12 and 13x12 in; nominal repair boards are 12x14 and 12x11 in.
- **40 core tests passed** with the CAD runtime, including actual inch DXF
  contour/mark coincidence at the right edge, cover sizing from clear width,
  invalid margins/landings and legacy scalar-margin behavior. Standard-library
  Python passed with four optional CAD/IFC cases skipped; Ruff passed.
- **Seven JS geometry tests**, **four Chromium tests** and the production build
  passed. Browser checks verify new sizes, zero right margin, preserved sink/stud
  references, unchanged saved lists after candidate edits and drawing-download
  hashes. Front model and cut-list screenshots were inspected. The existing
  Three.js bundle-size advisory remains.
- Regenerated baseline and viewer snapshots/packages from revision 29. Actual
  drywall drawings remain omitted where elevation/overlap is unknown. Hardware
  spacing of 16/24 in is recorded only as the owner's approach candidates; no
  fastening schedule, quantity or construction suitability is inferred.

November 18 commit preparation:

- Exact staged snapshots passed all **38 core tests** in the CAD runtime;
  system Python passed with four optional CAD/IFC cases skipped. Ruff passed.
- Added a fresh-process regression using `PYTHONHASHSEED=1,2,3`. This exposed
  ezdxf's nondeterministic ordering of internal CLASS records, which earlier
  same-process package tests did not catch. Cut packages now populate/sort
  those records before serialization; geometry and enclosure defaults are
  unchanged. Regenerated the revision-28 ZIP and its hash metadata.
- All versioned revision-28 reports and package artifacts reproduce
  byte-for-byte from the staged snapshot under all three hash seeds. The
  staged viewer passed six JS domain cases and a production build using
  cached dependencies and the existing optional drawing runtime.
- All four Chromium checks passed again during commit preparation: desktop
  WebGL, mobile controls, saved cut lists/downloads and stale-package rejection.
- The reusable renderer has a dedicated custom-page/annotation/color
  regression; its **17 enclosure tests** and lint pass on its staged snapshot.

Source, tests and dependency manifests are committed before their viewer and
field-evidence consumers. Local environments, generated frontend builds,
browser outputs and revision-cache directories remain ignored.

November 18 cut-list tab and reusable drawing package, revisions 27–28:

| Command / inspection | Result |
| --- | --- |
| `../fluidstack-change-auditor/.venv/bin/python -m unittest discover -s tests -q` | All 37 cases passed, including five new cut-list/package tests |
| `python3 -m unittest discover -s tests -q` | 37 cases ran; three optional IFC/DXF cases skipped under the standard-library runtime |
| Ruff on workbench/tests and enclosure `drawings.py` | Passed |
| `python -m pytest tests/test_enclosure.py -q` in the enclosure environment | All 16 cases passed |
| Default renderer comparison against its pre-change implementation | DXF and SVG exports byte-identical, including horizontal/vertical dimensions, rectangle and circle |
| `node tests/model.test.js` | All six viewer geometry cases passed |
| `npm run build` | Passed; revision 28 report, cut-list CSV and drawing package included in static build; existing Three.js size advisory remains |
| `PLAYWRIGHT_BROWSERS_PATH=/tmp/workbench-playwright npm run test:e2e` | Four Chromium cases passed: existing desktop/mobile model, cut-list/tab/download behavior, and stale-package rejection |
| Cut-list desktop/mobile screenshots and cardboard SVG in Chromium inspected | Lists readable, tables scroll within mobile viewport, outer cut and inner drywall outline align with the specified margins |

Cut-list tests independently verify lower 11 × 15, upper 11 × 14 and cover
11 × 10 in cardboard blanks; unchanged 9 × 14 and 9 × 13 nominal repair-board
outlines; no margin on access-facing edges; canonical inputs taking precedence
over study defaults; no mutation of field data; unknown drywall sizes remaining
unknown; invalid combinations withheld; and report CSV/JSON/manifest agreement.
Package tests audit inch DXF units, closed contours, actual cut dimensions,
nominal mark offsets, dimension entities, SVG XML, omitted unresolved pieces,
source/member hashes and deterministic ZIPs, including reordered JSON keys.

Browser checks verify tab keyboard navigation and return to the model, unchanged
saved cut lists after candidate edits, cardboard allowances, BOM relocation,
download bytes matching the archive hash, and refusal to offer a package from a
different revision/source. Earlier model tests initially matched two identical
summary labels after the tab was added; scoping their selectors to the Model
panel fixed that test ambiguity, and all four cases then passed.

The enclosure renderer gained optional page size, subtitle, annotation scale
and custom colors; its defaults remain unchanged. Workbench core reports retain
their standard-library path; `package-cuts` uses the existing optional enclosure
runtime. The current ZIP contains three proposed cardboard drawing pairs; actual
drywall drawings are withheld until saved dimensions are available. No stock,
purchase counts, final cuts, nesting/waste, external CAD round trip or physical
mock-up completion is inferred. No further browser work was needed in the
enclosure application for these optional renderer parameters.

November 18 cardboard-study acceptance, revision 26:

- Recorded owner acceptance for the cardboard trial and added
  [`mock-up-study.md`](../projects/garage-wall/mock-up-study.md), with a 60-minute
  field sequence, illustrative cardboard sizes and return record.
- Validated the updated record and regenerated baseline reports and the viewer
  snapshot. The morning queue now selects study first and inventory second,
  totaling 120 provisional minutes. The 30-minute wall/assembly review remains
  pending, with its original estimate preserved.
- Direct assertions verified unchanged canonical measurements, task statuses
  and actual-time records. No field study, final cutting or installation is
  marked complete from the owner's authorization.

This is a data/document update. Core/viewer behavior retains the revision 25
test record below; those suites were not rerun for the acceptance entry.

November 18 opening/support/pipe correction, revision 25 (supersedes the
revision 24 notched-board interpretation):

| Command / inspection | Result |
| --- | --- |
| `python3 -m workbench check` and baseline regeneration | Valid revision 25; only initial opening height/elevation are required to advance geometry; access fit remains unknown |
| `../fluidstack-change-auditor/.venv/bin/python -m unittest discover -s tests -q` | All 32 tests passed, including two optional IFC tests and new staged-repair cases |
| `../fluidstack-change-auditor/.venv/bin/ruff check workbench tests` | Passed |
| `node tests/model.test.js` in `web/` | Six cases passed: reported motion, nearest-tangent depth independent of radius, initial versus later areas, rectangular geometry independent of later width, invalid candidates, and radial checks for each stage |
| `npm run build` | Passed with revision 25 snapshot; existing Three.js bundle-size advisory remains |
| `PLAYWRIGHT_BROWSERS_PATH=/tmp/workbench-playwright npm run test:e2e` | Both desktop/mobile WebGL tests passed; unchanged canonical JSON, no uncaught page errors |
| Front and side screenshots inspected | Upper/lower rectangles leave side gaps open; shared left backer visible; cover reaches right stud; corrected pipe sits forward with the measured near tangent held fixed |

The field record now explicitly identifies 4.5 in as the gap from stud face to
the nearest tangent plane, not the fitting's farthest face. Actual fitting radius
and profile remain unmeasured. Browser radius changes preserve near z=+3.875 in;
the default assumed 2 in radius places the center at z=+5.875 in.
Initial full-width cover/board areas are independent of later narrowed opening
width. The core can retain unknown future width/offset, exposes a separate later
infill basis, and emits two initial rectangular pieces instead of side returns.
New tests verify area separation, initial geometry with unknown later dimensions,
unknown scrap/purchase quantities, strategy provenance and missing-board rejection.
Legacy geometry/IFC tests still pass; no actual garage IFC, fastener layout,
offcut recovery, physical construction or final access fit is claimed. Screw
symbols and member sections remain illustrative. Finishing remains deferred.

November 18 removable-panel staging update, revision 24:

| Command / inspection | Result |
| --- | --- |
| `python3 -m workbench check` and baseline report regeneration | Revision 24 validates; two repair boards and third cover recorded as planned, finish task/materials moved to later, opening dimensions and access fit still unknown |
| `../fluidstack-change-auditor/.venv/bin/python -m unittest discover -s tests -q` | All 30 core tests passed, including optional IFC tests |
| `../fluidstack-change-auditor/.venv/bin/ruff check workbench tests` | Passed |
| `npm test` and `node tests/model.test.js` in `web/` | Passed; six domain cases, including two-board polygon coverage, void preservation, either seam direction, blank/net area differences and edge-reaching candidates |
| `npm run build` | Passed; revision 24 snapshot included; existing Three.js bundle-size advisory remains |
| `PLAYWRIGHT_BROWSERS_PATH=/tmp/workbench-playwright npm run test:e2e` | Both desktop and mobile Chromium tests passed with real WebGL via SwiftShader |
| Front and cover-removal screenshots inspected | Two notched boards, unfinished seam, exposed screw symbols and third cover rendered; takeoff and split controls visible |

Browser checks now also exercise seam selection, hiding/restoring both repair
boards, illustrative blank dimensions, unchanged net area when the seam changes,
and withholding a two-notched-board blank plan when the opening reaches an outer
edge. Canonical JSON stays unchanged during interaction. The new one-hour
paper/cardboard mock-up is a proposed plan, not completed work or logged time.
Screw symbols do not select fastening quantities, spacing, locations or backing.
The core rectangular drawing/export partitions remain calculation regions;
physical two-board polygons are implemented in the Three.js study. No final
field opening or two-board garage IFC has been exported.

November 17 Three.js viewer update, revision 23:

| Command / inspection | Result |
| --- | --- |
| `npm install --ignore-scripts --no-audit --no-fund --cache /tmp/workbench-npm-cache` | Installed pinned Three.js/Vite dependencies; lockfile retained; Playwright 1.65.0 added for browser checks |
| `npm run build` in `web/` | Passed; self-contained static build includes validated field-report snapshot. Vite notes the Three.js bundle exceeds 500 kB uncompressed |
| `npm test` and `node tests/model.test.js` | Passed; four domain cases using synthetic inputs |
| `PLAYWRIGHT_BROWSERS_PATH=/tmp/workbench-playwright npm run test:e2e` | Two Chromium browser tests passed with real WebGL via SwiftShader: desktop and mobile |
| Desktop/mobile screenshots inspected | Model, candidate cover, controls and quantities visible; label collisions prompted priority culling and mobile label limits |
| `python3 -m workbench check` and baseline report regeneration | Revision 23 validates; access remains unknown and canonical opening/cover dimensions remain null |

The browser cases verify handle endpoint interaction, front/side/perspective
controls, candidate area updates, out-of-bound rejection, cover pull, assumed
stem registration affecting radial screening, schematic-context toggling, no
mobile page overflow, no uncaught page errors, and unchanged canonical JSON.
Dependencies and Chromium required network access; the local server/browser
needed permission beyond the sandbox's loopback restriction. All runtime model
assets are now local, including Three.js; no CDN is required by the viewer.
The existing core code and its 30-test record below were not changed or rerun
for this frontend/data/document update.

The 3D view is a proposed study with explicit unmeasured stem/profile/context
assumptions. UI lever-versus-rectangle checks are local 2D radial checks, not
workbench `preliminary_fit`, full collision detection, physical grip/service fit,
an approved backing/fastener detail or garage/laundry separation approval.
No field trial, construction progress, shopping quantity or actual work time
is inferred from browser interactions. There is no external deployment.

November 17 handle-motion update: **all 30 tests passed** under the existing
IFC environment and lint passed. Three added tests cover the local lower-left
quarter-turn, bounds including interior arc extrema, clockwise versus
counterclockwise travel, invalid evidence references/clock values, report
JSON/SVG/manifest output and unchanged access-screening unknowns. The generated
handle SVG was rendered and visually inspected for readable labels and the
reported clockwise lower-left motion. This verifies a radial reference study,
not actual gripping clearance, a final opening or a garage IFC model.

November 17 preliminary-model update: **27 tests passed** using the existing
IFC environment; system Python passed 25 with two optional IFC skips. Lint
passed. Two additional tests verify independent gross quantities with an
unknown access layout, no mutation or premature net/purchase/fit claims,
unknown-height handling, SVG/JSON/manifest output, and gross versus combined
fixed-board/overlapping-cover area. The scaled repair-envelope SVG was rendered
and visually inspected: dimensions and unknown-opening labels are legible.

Revision 17 retains the stud intact and records the owner's rejection of relief.
The block wall is corrected to perpendicular on the right, with no block wall
behind the repair. Preliminary gross area is 2.1875 ft² per layer and top/left
edge runs total 44 in; these do not become stock cuts or purchase counts.
`preliminary.md` and report JSON now expose the gross stage before a retained
opening is selected. Net BOM areas and access status remain unknown. The current
morning proposal totals 120 minutes: wall/condition notes and inventory, one
hour each. No physical trial, IFC of the garage, completion or actual time is
inferred. Earlier relief and scheduling entries below are historical records.

Earlier validation (before this update):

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

November 16 revision 7 field-only update: project validation and report
regeneration passed. Checks verified hand dimensions and their source date,
reported contact appearing in the summary, and retained opening/operation
envelope staying unresolved. CSV generation now writes LF line endings to avoid
trailing-whitespace findings in Git; all 25 code tests and lint were rerun and
passed after that output-format fix.

## Field state and outstanding work

- Revision 23 registers the local Three.js view and its assumption ledger.
  Imported measurements remain unchanged. Candidate values are session-local;
  they are not canonical retained-opening dimensions or stock specifications.
- Revision 22 records 6 o'clock open, 9 o'clock closed and clockwise closing,
  links the sourced 3.5 in radial observation and registers a generated local
  handle drawing. Idealized reach bounds are x/y −3.5 to 0 in relative to pivot;
  open tip is derived at 19.5 in below current hole top. Absolute pivot x,
  actual handle shape, gripping/depth envelope and access dimensions remain
  unknown. Data/report/hash checks passed; resolved baseline/clash issues and
  zero replacement-handle requirement remain unchanged. No field trial or
  actual time is invented.
- Revision 21 records owner-measured 3.5 in pivot-to-tip reach on the reversed
  existing handle. Radius is kept distinct from a selected opening or full
  swept hand/tool envelope; endpoint directions remain unknown. Existing leak
  and clash resolutions are retained. Record validation, generated reports and
  targeted evidence/hash checks passed; no code or extra full-suite run needed.
- Revision 20 records owner-reported no leaks and successful 180-degree reversal
  of the existing lever removing the clash. Baseline condition and bare-wall
  clash issues are resolved; the baseline observation task is complete with
  evidence. Stud relief remains rejected. The unused handle alternative has
  zero required quantity, while unknown inventory/order/use fields remain
  unknown. Opening/backing/cover geometry and the installed-cover trial remain
  pending; access screening still returns unknown. Record validation, report
  regeneration and targeted resolution/quantity/schedule/hash checks passed.
  No formal pressure test, general handle reversibility, final access fit or
  actual effort is inferred. No code changed or full-suite rerun was needed.
- Revision 19 records owner-confirmed fully dried cavity and removes the repeat
  dryness question. Remaining plumbing evidence is clarified as ordinary water-on
  leak observations and a later unforced-operation/leak check after interference
  resolution. No formal test, leak diagnosis or task completion is inferred.
  Record validation, report regeneration and targeted state/hash checks passed;
  no code change or additional full-suite run was needed.
- Revision 18 records laundry-room adjacency, a single existing garage-side
  5/8 in drywall layer and no visible markings. The garage/laundry separation
  repair/access-cover detail remains open, without assuming Type X, an hourly
  wall rating or a required rated door. Installed right/bottom supports are
  distinguished from uncounted loose inventory. Adjacency/layer questions are
  removed from the field worksheet; remaining condition/detail scope is
  provisionally 30 minutes with the original hour retained. Record validation,
  regenerated reports and targeted unknown-state/hash checks passed. No code
  changed, full-suite rerun or field completion claimed.
- [Initial project](../projects/garage-wall/project.json): one owner-reported
  plumbing replacement task complete; eleven follow-on tasks and six open issues.
  That report does not establish an inspected plumbing repair.
- Owner quick measurements: current **full repair hole** approximately 8.5 in
  stud-to-cut-edge width and 35 in height; expected straightened width about 9 in.
  These are separate field observations. The canonical repair envelope is a
  **proposed** 9 × 35 in study; final straightened height/support edges are not
  confirmed. The retained access opening remains unsized and unpositioned.
- Existing drywall thickness is owner-measured **5/8 in** (0.625 in), stored as
  measured with source. One existing garage-side layer is owner-confirmed; no
  visible markings identify board type. Laundry room adjacency is recorded. Inventory
  and required manual BOM quantities remain unknown. No dimensions are inferred
  from the photograph; the chat photo is not a calibrated survey or repository file.
- Added sourced references: cavity depth 4.1875 in from finished face, slop sink
  edge gap 2.25 in, right stud against block wall, pipe center offset 3 in from
  right stud side, valve pivot 16 in below current hole top. The stud-plane/pipe
  clarification is resolved: the nearest tangent plane of the widest fitting
  is 4.5 in in front of the stud plane, or **3.875 in in front of the finished face**, calculated from
  the 0.625 in plane offset. Valve pivot is approximately **19 in above current
  hole bottom** (35 − 16). These calculations locate references; they do not
  establish a hand/tool clearance envelope, a final opening or complete
  pipe/sink geometry.
- Laundry room adjacency and one existing layer are owner-confirmed. Assembly
  requirements, board type, backing and fastener zones remain to establish.
  Cavity dryness and no leaks are owner-confirmed; baseline condition is complete.
- Support observations now identify right stud and bottom horizontal member,
  no top crossmember or stud at the left cut edge, and another stud 6 in left
  of the full repair hole. The BOM scopes added backing to the top/left;
  footage, strip dimensions and attachment details remain unknown. No backing
  installation or final cut plan is claimed. Retained-opening/cover supports
  remain a separate detail. The owner confirms the earlier widest-point pipe
  measurement as the relevant obstruction; typical-pipe measurement is deferred.
- November 16 / revision 7: owner reports closed-position handle contact with
  the right stud and approximate hand thickness 1.5 in / width 3.5 in. Contact
  is a sourced qualitative condition (zero gap at the reported touch point),
  not fabricated collision geometry or an assertion that closure is prevented.
  Hand lengths are sourced observations without invented orientation, grip
  allowance or swept box. Full-travel/grip usability remains an open question.
- Revision 8: owner reports slight leftward pipe displacement while shutting
  off flow and proposes localized stud relief. The access issue now records
  observed operating interference. Relief is explicitly proposed, not performed
  or determined suitable; member role, attachments, relief extent and plumbing
  loading remain unverified. The [review note](../projects/garage-wall/clearance-review.md)
  scopes primary manufacturer/ICC guidance without asserting an installed valve
  model, local code applicability or permitted cut dimensions. The next 30-minute
  plan is documentation/initial review, not an assumed alteration completion.
- Revision 9: owner confirms an interior stud and side relief across its 1.5 in
  cross-section dimension. This is not recorded as 1.5 in removal or proof of
  nonbearing status. No numeric permissible side-cut depth is claimed. The
  review distinguishes general IRC stud-depth percentages and simple arithmetic
  from a verified detail applicable to this side cut.
- Revision 10 records the owner's explicit reply that bearing role is unconfirmed.
  Project validation and report regeneration passed for these field-only updates;
  no further code tests were needed and no notch work or allowance was inferred.
- Revision 11 records parallel ceiling joists and a proposed estimated relief
  range of 0.25–0.5 in across the 1.5 in thickness. The 16.7–33.3% and remaining
  1.25–1.0 in figures are arithmetic comparisons, not capacity or code findings.
  Bearing status, relief height/extent and an acceptable side-cut detail remain
  unresolved. Project validation and report regeneration passed; no notch
  execution, confirmed access envelope or actual minutes were inferred.
- Revision 12 records absent upstairs continuation of this wood wall, upper
  exterior-wall alignment with block masonry, and a concealed top connection
  requiring more wall opening to view. The combined interpretation is labeled
  a working hypothesis. No demolition is requested for continued planning, and
  bearing classification/relief suitability remain unresolved. The next block
  is provisional layout/material review from available evidence. Project
  validation and report regeneration passed; no code change or test rerun was
  needed for this field/document-only update.
- Revision 13 adds a conditional compact/T-handle kit candidate, based on
  manufacturer kit listings. Installed make/model/size, exact part, compatibility,
  operating effort and fit remain unverified. No quantity or order is selected.
  The next block identifies the valve from external markings and checks a
  listed kit before selecting wood relief. Project validation and report
  regeneration passed; no retrofit, disassembly, force-free operation or actual
  time was claimed. No code changed or additional full-suite run was needed.
- Revision 14 records Everbilt branding and the visible compliance markings from
  the owner's handle close-up. Exact valve body model/size and a compatible
  compact-handle kit remain unknown. The complete Everbilt tee-handle valve
  listing is distinguished from a retrofit kit. Identification scope no longer
  asks for the known branding. Record validation and report regeneration passed;
  no quantities, task completion, actual time or operating fit inferred. No code
  changed and no additional full-suite run was needed for this evidence update.
- Revision 15 records the November 17 owner report of 1/2 in, 250 and uncertain
  CWP/GWP body lettering. Nominal size is retained separately from geometric
  pipe dimensions. The conditional pressure-rating interpretation is not a model
  or supply-pressure measurement. Model/kit compatibility remains unresolved;
  no purchase, actual time or fit inferred. Record validation, report regeneration
  and targeted evidence checks passed. No code changed or full-suite rerun needed.
- Revision 16 records targeted conversion-feasibility research: no documented
  Everbilt lever-to-T kit located, without asserting none exists. Manufacturer
  replies supporting replacement handles on another brass model are scoped to
  that example. Further field model hunting is paused pending a supported parts
  path, and option review replaces the identification-first scope. Original and
  remaining estimates are retained; no time, purchase or fit inferred. Record
  validation, generated-report and targeted state checks passed. No code changed.
- The [field worksheet](../projects/garage-wall/field-worksheet.md) is ready for
  the owner and shortened to omit repeated full-hole/thickness measurements.
  Remaining essentials, a supported cutback/opening layout, cutting plan,
  material selection and a physical operating/removal trial are outstanding.
- Scheduling is development-stage and provisional: target 60-minute plans and
  120-minute available mornings. The original broad survey and interference-review
  plans are deferred. The current undated morning proposal is the accepted
  cardboard study followed by optional inventory, 60 minutes each. The remaining
  wall/assembly review retains a 30-minute allowance and its original hour
  estimate for another session. The owner reported quick field work but no
  actual minutes; no duration has been invented.
  Subsequent repair tasks need
  scoped plans after measurement. Actual estimate accuracy, calendar/reminder
  integration, material lead times and curing/elapsed-time scheduling are unverified
  or unimplemented; there is no promised completion date or automatic calibration.
- No measured garage IFC exists yet. Native Bonsai opening/editing of this
  workbench's export and the actual field fit have not been performed. IFC
  tessellation is verified through IfcOpenShell, not an independent authoring app.
- Historical initial geometry used two rectangular repair boards around a
  full-width access band and a separate uniform-overlap cover. Revision 42 uses
  two rectangular boards around a full-width 8-inch band; provisional cover
  supports are selected but overlap/fasteners and permanent access remain TBD. Viewer framing, fasteners and pipe profiles are schematic;
  no fastening detail, gypsum specification or future access mechanism is
  selected. Core obstacle/envelope screening uses bounding boxes.
- A `preliminary_fit` is only a screening result. It does not certify service
  utility, ergonomic reach, wall requirements or suitability of a temporary cover.
- Edits are single-writer local JSON with local revision backups; no multi-user
  locking, automatic external-model revision detection, restoration command or
  tamper-proof history. Direct JSON edits need explicit validation and Git review.
- No purchases, external communications, deployment or physical work performed.
  The November 18 commit preparation records the implementation and evidence
  in dependency order; it does not advance field completion.
