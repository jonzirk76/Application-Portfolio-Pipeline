# Operation Stir Fry engineering review workplan

Prepared November 26, 2026 against repository commit `62a72ec`, with a clean
working tree before this planning change. Updated after implementation:
**Priority 0 is implemented; owner workflow review remains pending.** See the
[implemented workflow](../pilots/project-workbench/docs/review-workflow.md) and
[validation record](../pilots/project-workbench/docs/validation.md). Priorities
1–4 remain proposals. The original sprint contract below is retained as its
acceptance reference.

Extend the physical project workbench with an engineering package review loop:
compare issued cut artifacts with the canonical project, locate discrepancies,
record a proposed correction, regenerate the package and preserve revalidation
evidence. Use an isolated demonstration derived from the residential garage
project. This provides the strongest immediate connection between existing
software, practical engineering feedback and both submitted applications.

The initial request was for a workplan. The owner subsequently authorized
implementation. The first sprint extends the workbench without altering the
live garage record; its demonstration mutations use isolated copies.

## Research and role alignment

### Exodigo

The [requested BIM Automation Engineer listing](https://careers.suffolktech.com/companies/exodigo/jobs/100782073-bim-automation-engineer)
was available through the search index, although direct retrieval failed. An
[alternate Austin listing](https://careers.suffolktech.com/companies/exodigo/jobs/100782077-bim-automation-engineer)
supplied the broader role description. Treat these as public job-board copies,
not evidence of an internal implementation.

The role combines Python with .NET or TypeScript, BIM automation, practical LLM
workflows and direct collaboration with engineering users. Civil deliverables,
CAD standards and adoption matter; MCP, IFC 4.3, LandXML, Bentley/GIS and document
AI appear as additional relevant experience. The useful portfolio signal is a
documented workflow that engineers can evaluate and repeatedly use, including
explicit model QA and evaluated tool operations. These priorities come from the
[role description](https://careers.suffolktech.com/companies/exodigo/jobs/100782077-bim-automation-engineer).

Exodigo publicly describes utility, foundation and geotechnical mapping,
comparison with existing records, depth information, conflict identification and
expert validation. That supports a later demonstration of utility uncertainty
and revision QA; it does not establish access to sensing algorithms or internal
schemas. The product page was retrieved through indexed content after direct
access returned 403. [Exodigo on-site reality capture](https://www.exodigo.com/solutions/on-site-reality-capture)

### Structured AI

The [Forward Deployed Engineer listing](https://getstructured.ai/careers/forward-deployed-engineer/)
was retrieved directly. Its central responsibility is the customer feedback
loop: understand engineering users' problems, scope fixes, implement and test
them in Python or TypeScript, work through pull-request review and confirm the
result with the requester. AEC experience is a bonus. This is a stronger reason
to demonstrate one well-explained feedback-to-fix example than to build a large
generic agent application.

Structured AI describes sourced drawing checks, drawing-set questions,
coordination overlays and integrations with design tools. Its public BIM
workflow links findings to elements and sheets and retains reviewer approval
before changes. These are company-described product capabilities, not
independently tested results. They motivate traceable findings and controlled
corrections in this portfolio. [Features](https://getstructured.ai/features/),
[BIM workflow](https://getstructured.ai/bim-workflow/)

### Requirement to portfolio matrix

| Requirement | Role connection | Existing evidence | Planned evidence or remaining gap |
| --- | --- | --- | --- |
| Interpret engineering workflow and ship a useful fix | Both roles | Garage project contains sourced measurements, changing designs, inventory and actual field feedback | Sprint 1 records a request, an explicit software correction and revalidation; collect an owner walkthrough afterward |
| Python and browser engineering tools | Both; TypeScript explicitly appears in both listings | Python engines, TypeScript IFC viewer, JavaScript Three.js workbench | Extend the current workbench without a frontend migration |
| BIM/CAD automation and coordinated deliverables | Exodigo explicitly; relevant product context for Structured AI | IFC4 ingestion, generated DXF/SVG details, schedules and cut packages | Sprint 1 checks emitted rectangular cut artifacts against canonical inputs |
| Revisions, source evidence and QA | Exodigo delivery context; Structured AI product context | Content-addressed IFC snapshots, enclosure dependency checks, workbench source hashes | Sprint 1 unifies finding evidence and correction history within the workbench |
| Customer discovery, prioritization and Git review | Explicit in Structured AI; user adoption in Exodigo | Residential owner feedback and dependency-ordered commit policy | Record a concrete problem statement, acceptance criteria and owner feedback separately from automated checks |
| LLM tools, retrieval and evaluations | Explicit in Exodigo | Deterministic functions and typed FastAPI contracts; no demonstrated LLM workflow | Priority 1 adds bounded tools and an evaluated orchestration example |
| Civil systems, Autodesk/Bentley or GIS integration | Explicit in Exodigo | Generic IFC and enclosure examples; no native civil integration demonstrated | Priority 2 utility fixture and a later small native adapter; openBIM alone does not close this gap |
| Drawing/document AI | Exodigo nice-to-have; Structured AI product context | Generated drawings and structured records; no arbitrary drawing extraction | Priority 3 bounded PDF ingestion, evidence locators and extraction evaluation |

The candidate's industrial experience supplies interview context. The supplied
project value, fabrication counts and steel weight are not repository evidence
or demo data. No internal stack beyond the public material above is inferred.

## Repository capability audit

### Reusable implementation

| Capability | Source inspected | Current behavior and boundary |
| --- | --- | --- |
| IFC revision extraction and comparison | [`engine/audit.py`](../pilots/fluidstack-change-auditor/engine/audit.py) | IFC4, supported rectangular beam/column extrusions, quantities, placement/material changes, identity diagnostics and synthetic procurement impacts. This is not a general extractor for residential panels or civil networks. |
| Immutable IFC evidence and HTTP workflow | [`engine/store.py`](../pilots/fluidstack-change-auditor/engine/store.py), [`api/main.py`](../pilots/fluidstack-change-auditor/api/main.py) | SQLite stores original bytes, snapshots and audit reports; local upload, compare, evidence and browser flow already exist. |
| Drawing dependencies and stale detail checks | [`enclosure/audit.py`](../pilots/fluidstack-change-auditor/enclosure/audit.py), [`enclosure/store.py`](../pilots/fluidstack-change-auditor/enclosure/store.py) | Enclosure fields drive document dependency comparisons and alignment findings; packages retain artifact bytes. A useful precedent, but currently tied to the enclosure schema. |
| Shared drawing generation | [`enclosure/drawings.py`](../pilots/fluidstack-change-auditor/enclosure/drawings.py), [`workbench/cut_package.py`](../pilots/project-workbench/workbench/cut_package.py) | The workbench already imports the enclosure `Sheet` renderer. Cut ZIPs include DXF/SVGs, CSVs, canonical project, cut records and SHA-256 manifest; unresolved parts are omitted explicitly. |
| Residential canonical data and revisions | [`workbench/model.py`](../pilots/project-workbench/workbench/model.py), [`workbench/__main__.py`](../pilots/project-workbench/workbench/__main__.py) | Validated JSON, sourced measurements/proposals, stable record IDs, task blockers, BOM and CLI edits. `save_revision` checks the previous digest and saves local backups; this is single-writer storage. |
| Geometry and engineering screening | [`workbench/model.py`](../pilots/project-workbench/workbench/model.py), [`workbench/cuts.py`](../pilots/project-workbench/workbench/cuts.py) | Parametric repair layouts, cut dimensions, takeoff and clearance-envelope bounding-box screening. Missing field evidence stays unknown. |
| Reports and field workflow | [`workbench/report.py`](../pilots/project-workbench/workbench/report.py), [`workbench/inventory.py`](../pilots/project-workbench/workbench/inventory.py), [`workbench/schedule.py`](../pilots/project-workbench/workbench/schedule.py) | JSON/CSV/SVG/Markdown output, inventory evidence, provisional schedules and actual-time records. Unknown inventory is distinct from zero stock. |
| Browser workbench | [`web/src/main.js`](../pilots/project-workbench/web/src/main.js), [`web/src/model.js`](../pilots/project-workbench/web/src/model.js), [`prepare-data.mjs`](../pilots/project-workbench/web/scripts/prepare-data.mjs) | Three.js study and saved cut/BOM view; generated static data, no workbench write API. Candidate browser settings do not update the canonical record. |
| Optional residential IFC generation | [`workbench/ifc.py`](../pilots/project-workbench/workbench/ifc.py) | Stable product GUIDs derived from project/part identity and source properties. Export requires complete supported geometry, thickness and cover overlap. Current `cover: null` prevents using the live project as a complete IFC demo. |

The prompt's “My House Compiler” is treated here as context for the implemented
physical project workbench. No separate subsystem with that name was found in
the inspected tracked source. There is no need to create a new pilot or rename
the existing one.

### Current residential demonstration data

[`projects/garage-wall/project.json`](../pilots/project-workbench/projects/garage-wall/project.json)
is revision **49**. The proposed coverage envelope is **12.5 × 38 inches**,
with **12.5 × 16.25** and **12.5 × 13.75 inch** boards around an 8-inch band.
Reported backing cuts and dry fit, ordered panels and open datum questions are
recorded independently. The current cut archive contains nine drawings; access
checks remain `unknown`, and actual cover dimensions are unresolved. See the
[pilot README](../pilots/project-workbench/README.md) and
[validation record](../pilots/project-workbench/docs/validation.md).

Use a frozen copy with its original commit, revision and digest recorded.
Apply demonstration mutations only to that copy, mark them synthetic/proposed,
and retain the original field record. A successful package check must preserve
the final-cut hold and unknown physical access conditions. The existing
[`tests/fixtures/project.json`](../pilots/project-workbench/tests/fixtures/project.json)
remains the synthetic basis for most unit tests; avoid coupling general tests
to revision 49's changing field snapshot.

### Verification performed for this plan

| Command and location | Result on November 26 |
| --- | --- |
| `python3 -m workbench check` in `pilots/project-workbench` | Exit 0; revision 49, proposed geometry, no geometry errors, access unknown |
| `../fluidstack-change-auditor/.venv/bin/python -m unittest discover -s tests -q` in the workbench | 67 tests passed, including the optional drawing runtime |
| `.venv/bin/python -m pytest tests/test_audit.py tests/test_bonsai_roundtrip.py tests/test_enclosure.py -q` in the IFC pilot | 42 selected engine/authoring-fixture/enclosure tests passed |
| `npm test` in workbench `web` | JavaScript model test command passed |
| Baseline ZIP inspection | Revision 49 embedded project equals the live JSON; all listed artifact hashes match; nine drawings present |

No browser, server/API, new Bonsai session or native Autodesk check was run for
this plan. The pilot validation records contain earlier evidence and remaining
gates. In particular, the workbench does not have a measured, independently
opened residential IFC round trip. Existing lockfiles/runtime compatibility
should be retained: Vite 7.3.8 and the IFC viewer's web-ifc 0.0.77 have documented
reasons. Core workbench commands use Python 3.10+ standard-library code; optional
CAD uses the sibling Python 3.12+ environment. Do not add a core CAD dependency.

## Implementation approach and library choices

| Area | Decision | Public implementation reference |
| --- | --- | --- |
| Initial ingestion | Read the repository's existing ZIP contract, canonical JSON, cut JSON/CSV and emitted DXFs. Use standard-library ZIP/JSON/CSV plus the already pinned ezdxf runtime. | [ezdxf loading and audit behavior](https://ezdxf.readthedocs.io/en/stable/drawing/recover.html) distinguishes parse/audit errors from semantic correctness. Preserve original bytes and avoid silently repairing inputs. |
| IFC metadata requirements | Reuse the current extractors only for their supported entities. Evaluate IfcTester for a later bounded property requirement set. | [IfcTester](https://docs.ifcopenshell.org/ifctester.html) validates IFC against Information Delivery Specifications and exports reports; it does not replace geometric or cross-artifact rules. |
| Spatial validation | Keep current bounding-box screening for the residential case. Later use geometry-tree intersection, collision or clearance methods according to an explicit rule. | [IfcOpenShell geometry tree](https://docs.ifcopenshell.org/ifcopenshell-python/geometry_tree.html) documents the different semantics and contact evidence. |
| Issue interchange | Make internal findings easy to map to topics, components and viewpoints; defer BCF serialization until there is a tested consuming viewer. | [buildingSMART BCF XML](https://github.com/buildingSMART/BCF-XML) and [IfcOpenShell BCF support](https://docs.ifcopenshell.org/autoapi/bcf/v3/bcfxml/index.html). Internal JSON is not claimed to be BCF compliant. |
| Agent interfaces | Add a thin typed adapter over verified Python operations after the review core works. Keep CLI/API/tool outputs equivalent. | [MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) provides input/output schema and structured result contracts. Pin and test a compatible SDK/protocol version when implemented. |
| PDF ingestion | Later support a small declared class of digitally generated sheets, with page and region provenance and abstention on ambiguous extraction. | [pypdf extraction limits](https://pypdf.readthedocs.io/en/stable/user/extract-text.html): text extraction does not perform OCR or reconstruct drawing semantics. Raster OCR requires its own evaluated adapter. |

No new library is necessary for the first sprint. Avoid extracting a universal
cross-pilot framework before a second consumer proves the boundary. Put pure
review rules behind small functions so later adapters can reuse them. Keep the
existing IFC and enclosure APIs intact.

The current cut-package manifest has no explicit schema/generator version.
Recognize that exact existing structure through a legacy adapter and record the
review adapter version separately. Version any new review envelope explicitly;
do not reject existing packages merely because they predate that envelope.

## Prioritized roadmap

Effort ranges are planning estimates for one implementer, including tests and
documentation, not measured delivery promises. Each row depends on a usable,
validated predecessor unless the stated gate says otherwise.

| Priority | Extension | Estimated effort | Exit evidence and portfolio value |
| --- | --- | --- | --- |
| 0 | Residential package review and correction loop | 12–16 focused hours over 1–2 days | Source-linked discrepancies, CLI correction, browser navigation, regenerated package and before/after evidence. Demonstrates both roles' workflow focus using actual reusable code. |
| 1 | Typed operation contracts and evaluated agent orchestration | 1–2 additional days | `inspect_package`, `validate_package`, `get_finding`, `propose_change` and `export_review`; actual MCP client invocation and saved evaluation transcripts. Separate read-only inspection from changes requiring a human decision. |
| 2 | Synthetic utility corridor and uncertainty review | 2–3 additional days | Pipes/conduits, foundation and excavation in an explicit local coordinate frame; independently asserted clash/clearance cases, depth intervals and revision findings. Demonstrates Exodigo domain transfer. |
| 3 | Bounded PDF and schedule adapter | 2–4 additional days | Generated sheet plus CSV/JSON schedule with known values; page/region-linked extraction, discrepancy checks and ambiguous/raster negative controls. Demonstrates Structured AI product adjacency and Exodigo document tooling. |
| 4 | Interoperability, native integration and selective regeneration | Separate spikes of 1–2 days, then re-estimate | BCF export opened in a second tool; a small authorized Autodesk/Bentley adapter if available; dependency graph proving unchanged outputs can be retained. Native software availability is a gate. |

Priority 1 must include an actual evaluated LLM/tool workflow before claiming
Exodigo's practical LLM requirement is demonstrated. Use a small versioned set
of clear requests, ambiguous units, stale revisions, unsupported formats and
requests to apply changes without approval. Record tool arguments, expected
outcomes, abstentions, failures, model/version, latency and cost. The agent may
propose an operation; deterministic code computes the result. Provider choice
and credentials are implementation-time decisions, outside the first sprint.

For Priority 2, define utility depth as a sourced interval with a datum; report
nominal interference separately from potential interference under uncertainty.
Unknown datum or coordinate transform yields `unknown`. Build a synthetic
fixture independently, without adapting employer data or making sensing,
ASCE utility-quality or certified excavation-safety claims. Use the existing
IFC viewer for supported IFC geometry without routing civil objects through
the beam/column procurement extractor. IFC4 is sufficient for the first bounded
fixture; IFC 4.3/LandXML mapping requires its own schema and interoperability
validation.

## First sprint contract

### User story and scope

A reviewer opens a garage cut package after a proposed dimension revision. They
can distinguish an old package, an inconsistent cut schedule and an incorrect
emitted part outline, inspect the evidence, and propose a bounded correction.
The implementer accepts the proposal against its expected source revision,
regenerates outputs and reruns review. The report retains the original finding
and the later result.

Support **existing rectangular drywall parts** in the current layout. Cardboard,
wood and historical L/internal-cutout layouts may be listed and linked, but
unsupported outline checks return `not_applicable` with a reason. The first
sprint does not parse arbitrary DXF annotations, PDFs or external IFCs. It uses
full package regeneration; selective regeneration is deferred.

The browser displays findings and their source/model targets. Corrections use
the local CLI in this sprint, with the accepted request and result subsequently
visible in the browser. Browser writes, authentication, concurrent review,
cloud deployment and a general approval engine are outside this slice.

### Proposed data contracts

Keep these records in `pilots/project-workbench/workbench/` using typed
standard-library records and explicit validation. Do not migrate the live
project schema merely to hold a demonstration review.

| Record | Required information |
| --- | --- |
| Package snapshot | Package ID, raw ZIP SHA-256, embedded source project/revision, existing `model.digest` value, per-file byte hashes, schema/generator version and original artifact bytes |
| Artifact locator | Artifact ID, archive member, format, source digest and supported locator: JSON path, CSV stage/part/field, DXF layer/entity handle or SVG part ID |
| Finding | Logical finding key, run-specific occurrence ID, rule ID/version, result, severity, object/part ID, expected and observed values, units/tolerance, evidence locators and suggested action |
| Review run | Inputs and their hashes, rule versions, sorted results, coverage/unsupported items and run ID; capture time/actor separately from deterministic semantic output |
| Change request | Request ID, finding reference, expected project digest, allowlisted measurement key, old/proposed value and unit, proposal status, rationale and reviewer decision |
| Correction result | Accepted request, before/after project digests and revisions, generated package hash and revalidation run; retain failed or rejected attempts |

Use `(project_id, stage, part_id)` for package part identity; do not substitute
display titles, DXF handles or browser mesh indices. Derive the logical finding
key from rule/version and target/field so it can recur across revisions; each
run occurrence also binds exact evidence hashes. Preserve the current project's
digest algorithm for compatibility, and distinguish its canonical JSON hash
from raw source-file and ZIP byte hashes.

Keep checks independent from disposition: rule results are `pass`, `fail`,
`unknown` or `not_applicable`; a reviewer can record `open`, `accepted_for_fix`,
`dismissed_with_reason` or `resolved_by_revalidation`. Only a subsequent evaluated
pass resolves a detected defect after correction. Missing or unsupported
evidence cannot become a pass. These are software review states, not engineering
release authorization.

### Deterministic rules

| Rule | Supported behavior | Required negative control |
| --- | --- | --- |
| `PKG-001` integrity and references | Check listed member presence/hash, duplicate members/part keys, supported schema and target references. Preserve input bytes. | Missing file, hash mismatch or duplicate key cannot produce a clean review. |
| `REV-001` package currency | Compare embedded project ID/revision/digest with the explicitly selected current project; distinguish a valid historical package from a current issue. | A correctly hashed old package still reports stale; identical current source produces no stale finding. |
| `CUT-001` schedule agreement | Parse supported `cut-list.csv` rows and compare rectangular drywall width/height/quantity with `cut_lists(current_project)`, using explicit units and stage/part IDs. | A wrong CSV dimension is detected even when its manifest hash is recomputed. |
| `DXF-001` outline agreement | Read the emitted rectangular `W-CUT` closed contour and compare side lengths with the canonical part dimensions; identify file/layer/handle. Check inch units and reject ambiguous multiple contours. | A wrong outline is detected with all hashes valid; a valid shape translated in sheet space still passes. |
| `FIELD-001` unresolved field evidence | Surface existing final-cut holds and unknown access status, with their project issue/measurement references. Reuse current logic. | Correcting package artifacts never resolves field unknowns or asserts construction suitability. |

Use a documented initial comparison tolerance of **0.001 inch** for supported
cut dimensions; this is a serialization/demo setting. Test below, at and above
the threshold. Quantity comparisons use their declared units; no automatic
conversion between stock panels, cut parts, area and backing length. For stale
sources, report currency first and label or skip dependent dimension checks so
the reviewer does not receive misleading duplicate discrepancies.

### Demonstration and acceptance sequence

1. Freeze revision 49 as residential provenance in a separate demo directory.
   Generate package A. Derive a separate B with a synthetic proposed height
   change **38 → 39 inches**. Keep all real field observations and holds intact.
   The top proposed board becomes **14.75 inches** high; the bottom board stays
   **16.25 inches**. Reported backing cuts stay unchanged.
2. Review unchanged A against A: supported artifact checks pass while field
   conditions remain unknown. Review old package A against B: identify staleness
   even though A's own hashes remain valid.
3. Generate a valid B package and make independent corrupted copies: change one
   CSV dimension; change one rectangular DXF outline. Recompute the relevant
   artifact hashes to prove semantic checks work independently of integrity.
   Keep a separate unrehashed corruption case for `PKG-001`.
4. In the existing viewer, select a finding and highlight the corresponding
   repair part. Show the source measurement/path and actual CSV row or SVG
   drawing preview beside expected/observed values. DXF download and its entity
   locator provide source evidence; no browser DXF editor is required.
5. Record a structured synthetic reviewer request to revise B's proposed height
   **39 → 38.5 inches**. Preview the change, explicitly accept it through the
   CLI, then apply through the validated revision path. C's top board becomes
   **14.25 inches**. Reject an outdated expected digest before any write.
6. Generate a fresh package from C and rerun the same rules. The stale/corrupt
   artifact cases retain their historical findings; C has no supported package
   discrepancies. Field access and the final-cut hold remain unresolved.
7. Export a review ZIP containing original reviewed inputs, before/after JSON
   and Markdown reports, correction/decision records, generated outputs,
   manifest, rule versions and source provenance. Reruns have stable semantic
   results; any timestamps and local actor labels are explicitly run metadata.

Demonstration mutations must have distinct IDs/labels and never overwrite the
live residential project or its committed baseline. The example correction is
a software exercise, not a new owner measurement or physical-work report.

### Work breakdown and proposed files

| Order | Budget | Implementation target | Exit gate |
| --- | --- | --- | --- |
| 1 | 1 hour | `tests/fixtures/review/` generator/provenance; snapshot current baseline checks | Clean, stale and corrupt cases with independently specified expected values |
| 2 | 4 hours | New `workbench/review.py`; tests for package reading, contracts and rules | Headless review detects defects, preserves unknowns and emits stable JSON |
| 3 | 2 hours | New `workbench/review_changes.py`; additive CLI subcommands in `__main__.py` | Preview/accept/apply/revalidate with source-hash guard and no live-project mutation |
| 4 | 3 hours | New `web/src/review-view.js`; integrate part selection and artifact panel with existing viewer | Finding → correct part → exact evidence, including unsupported/missing cases |
| 5 | 2 hours | New `workbench/review_demo.py`; review export; pilot README and validation record | One reproducible demo command, portable evidence ZIP and short walkthrough |
| Reserve | 0–4 hours | Fix correctness/integration blockers and clean-directory reproduction | Full scoped acceptance or explicit reduced result |

Keep ZIP inspection in memory or a bounded temporary workspace: reject absolute
or parent-traversal members, cap uncompressed size/member count, and never
execute or fetch embedded references. Render artifact text as text. Preview only
repository-generated SVGs through a restricted embedding path. These checks
belong with the new package import boundary.

The implemented CLI names are `review-package`, `propose-review-change`,
`apply-review-change` and `review-demo`. Keep their
handlers thin and expose pure functions to Priority 1's tool adapter. A read
operation takes an explicit current project and input archive; output paths
must not collide with either. Applying a request uses the existing validation
and `save_revision` behavior and retains single-writer limitations. If review
metadata cannot be saved after the project changes, preserve before/after
evidence and report an incomplete operation that can be reconciled safely.

Avoid adding FastAPI just to support this sprint. Extend `prepare-data.mjs`
with an explicit demonstration source/output option for static review data;
keep its default current-project behavior. Demo builds and tests must never
advertise a stale archive after a failed generation.

### Validation and release gates

Run existing workbench Python/JavaScript checks plus focused review tests. Add
independent assertions for old-package currency, recomputed-hash semantic
corruption, duplicate IDs, units, tolerance boundaries, missing/unsupported
geometry, unknown field evidence, stale correction requests and failed writes.
Test deterministic output in separate processes. Re-run enclosure tests if
the shared renderer changes; prefer leaving it unchanged for this slice.

Add one browser flow proving finding selection maps to the correct part and
source evidence, and that the corrected report can be loaded/downloaded.
Build the production frontend and verify the demo from a clean directory with
the documented drawing runtime. The current pilot records a sandbox limitation
for FastAPI TestClient thread wakeups; any later API work must run that suite in
a compatible environment and record the result.

At hour 8, require a working headless audit and correction path. If that gate
fails, finish correctness/reporting before browser work. If evidence navigation
cannot be completed within 16 hours, record a **reduced CLI demonstration**;
do not claim the browser acceptance criterion passed. Retain the full acceptance
backlog and record actual effort, rather than adding decorative UI or silently
changing the success criteria.

The owner walkthrough should ask whether the finding identifies the right part,
whether its evidence explains the discrepancy, and whether the correction
solves the original request. Record observations and follow-up tickets. A local
owner exercise demonstrates a feedback loop; it is not external customer
adoption or a measured commercial time saving.

## Architectural decisions and unresolved questions

| Decision or question | Current disposition |
| --- | --- |
| Where does the extension live? | Implement in `pilots/project-workbench/`; program strategy stays in `docs/`. Reuse the enclosure renderer through its existing boundary. |
| Should the two viewers be merged? | Defer. The residential Three.js viewer supplies the first slice; the existing IFC viewer remains available for IFC-specific work. |
| Is a common database required? | No. Immutable local review bundles and guarded single-writer project edits suffice initially. Evaluate SQLite only when mutable review querying or a second workflow requires it. |
| What is authoritative? | Canonical saved project and sourced measurements/proposals; emitted files are independently checked projections. Browser candidate state has no authority. |
| Which unknowns must remain visible? | Garage coverage/datum hold, cover dimensions, access envelopes, support/fastener suitability and inventory uncertainty. A clean artifact check cannot resolve them. |
| Are issued warnings themselves validated? | Sprint 1 carries source holds into the review. Parsing arbitrary annotation text or proving all drawing warnings are present is a later rule. |
| How is selective impact established? | Sprint 1 reports direct measurement → derived cut part links, but regenerates the full package. General dependency graphs and cached generation await measured need. |
| How much native Autodesk/Bentley experience is demonstrated? | Current portfolio has DXF output and historical Autodesk Viewer evidence, with native verification gates still documented. Native API integration requires its own tested adapter and accessible software. |
| What is the next scope decision? | After Sprint 1 evidence, prioritize evaluated agent tools for Exodigo readiness or a bounded document adapter for a concrete interview/customer scenario. Do not infer a company's preferred internal architecture. |

Keep all fixtures independent, synthetic or authorized personal data. Never use
employer code, project artifacts or confidential rules. Software checks are
consistency evidence; engineering judgment and applicable release procedures
remain human responsibilities.

## Documentation and commit sequence

The original planning change belongs under `docs(program)`. For the implementation
follow the [commit policy](commit-policy.md), with the
existing `workbench` scope and tests alongside each behavior:

1. `feat(workbench): validate issued cut packages against project revisions`
   Include fixture generator, contracts, rules, headless CLI and their tests.
2. `feat(workbench): apply reviewed corrections with revision guards`
   Include proposals, decisions, guarded edits, revalidation and failure tests.
3. `feat(workbench): link review findings to parts and source artifacts`
   Include static demo preparation, viewer integration and browser checks.
4. `feat(workbench): export reproducible review demonstrations`
   Include end-to-end runner, audit bundle, README, measured validation and
   walkthrough evidence. Combine tightly coupled consumers if needed to keep
   every intermediate commit usable.

The pilot README must describe commands that actually exist. Its validation
record must separate new executed checks, earlier evidence and outstanding
work. Version fixture sources/provenance and deliberate review evidence; keep
`.history/`, environments, `build/`, `web/dist/`, generated `public/data/` and
test captures ignored. Record hiring/interview value as an intended outcome
until there is actual feedback. Publishing and external communication remain
separate from the local implementation and commits.
