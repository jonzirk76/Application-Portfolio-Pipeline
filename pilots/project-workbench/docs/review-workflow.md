# Engineering package review and corrections

The workbench checks an issued cut package against an explicitly selected saved
project, links findings to parts and original artifacts, and supports proposed
measurement corrections through the CLI. It reuses the existing cut generator,
enclosure drawing renderer and Three.js viewer. Browser controls remain an
unsaved study.

## Run the demonstration

From `pilots/project-workbench`, with the existing drawing environment installed:

```bash
../fluidstack-change-auditor/.venv/bin/python -m workbench \
  --project tests/fixtures/review/residential-r49.json \
  review-demo --out build/review-demo
```

The output directory must be new. Open `build/review-demo/README.md`, the cases'
`review.md` reports, or `review-bundle.zip`. The ZIP contains original inputs,
reports, the synthetic request and decision, before/after projects, replacement
package, resolution links and a manifest of all included byte hashes. Ignored
revision backups are excluded from the portable bundle.

For the browser, from `pilots/project-workbench/web`:

```bash
npm ci
npm run prepare:review
npm run dev
```

Open [the isolated CSV-error demonstration](http://127.0.0.1:5174/?review=demo&case=csv&tab=review).
The **Package review** tab offers six cases. **Inspect** shows expected/observed
values and exact source locators; **Locate part** outlines the saved canonical
part in red and displays its evidence below the model. The SVG is a companion
drawing preview; the downloaded DXF and its recorded contour are the actual DXF
check evidence. Changing the case loads that case's own current model and report.

The default [project view](http://127.0.0.1:5174/) also has a package review.
Normal `prepare:data`, development and production builds generate it when the
drawing runtime is available. `prepare:review` additionally creates the isolated
cases. `WORKBENCH_DRAWING_PYTHON` can select an existing compatible CAD runtime.

### Suggested owner walkthrough

1. In the CSV case, inspect the failing `CUT-001` result for
   `drywall/repair-top`: the canonical height is **14.75 inches**, while the CSV
   says **15.75**. `PKG-001` passes because the deliberately wrong CSV has a
   recomputed artifact hash.
2. Locate the upper board and compare the highlighted saved part with the
   source measurement and cut row. The proposed full envelope is 39 inches high.
3. Select the DXF case. Its upper contour is one inch too tall, independently
   of the correct CSV and companion SVG. Inspect the DXF layer, entity handle,
   points and source download.
4. Select the stale case. Its original package remains internally valid but
   belongs to an older project revision. Dependent dimension checks abstain.
5. Select corrected. The synthetic accepted request changes the proposed
   envelope to **38.5 inches** and the top board to **14.25 inches**. Package
   discrepancies clear. Field issues and access uncertainty remain visible.
6. Download the report and evidence bundle. Review the scripted decision label
   and before/after records. This is not an owner approval or new field evidence.

Useful feedback: does the finding identify the correct part, does its evidence
explain the discrepancy, and does the replacement package address the request?
Record owner feedback separately from software verification.

## Review another issued workbench package

From the pilot directory:

```bash
../fluidstack-change-auditor/.venv/bin/python -m workbench \
  review-package projects/garage-wall/baseline/cut-package.zip \
  --out build/package-review --with-evidence
```

Use global `--project PATH` before the subcommand to select another current
project. Results are `review.json` and `review.md`; `--with-evidence` copies
bounded original archive members below `artifacts/`. Inputs are preserved.
Exit **0** means no evaluated failures, **1** means review failures, and **2**
means an invalid input or command. Exit 0 can include unknown/unsupported results;
inspect the coverage and findings before interpreting it.

The checker accepts the existing unversioned cut-manifest structure as its
legacy contract. New review reports use schema version 1 and an explicit engine
version. Only rectangular drywall dimensions and four-corner, axis-aligned
`W-CUT` DXF polylines are evaluated geometrically. Other parts/layouts are
`not_applicable`; absent CAD support yields `unknown`, not a pass.

## Propose and apply a correction

First generate the demo above. Work only on a copy for this exercise:

```bash
cp build/review-demo/stale/inputs/current-project.json build/review-practice.json
review_occurrence=$(python3 -c 'import json; r=json.load(open("build/review-demo/stale/review.json")); print(next(f["occurrence_id"] for f in r["findings"] if f["rule"] == "REV-001"))')
../fluidstack-change-auditor/.venv/bin/python -m workbench \
  --project build/review-practice.json \
  propose-review-change build/review-demo/stale/review.json \
  "$review_occurrence" patch_height 38.5 --unit in \
  --rationale 'Synthetic practice correction; not a field measurement' \
  --out build/practice-request.json
```

Inspect the request before applying. It binds the finding, old measurement,
expected project hash, proposed value and rationale. Proposal creation validates
the candidate and leaves the project untouched. The correction always records
the new dimension as **proposed**.

```bash
../fluidstack-change-auditor/.venv/bin/python -m workbench \
  --project build/review-practice.json \
  apply-review-change build/practice-request.json \
  --accept --reviewer 'Local practice reviewer' \
  --out build/practice-operation
```

The operation directory must be new. Application preflights the drawing runtime,
retains the prior project and writes an acceptance journal before saving through
the existing revision mechanism. It regenerates the whole package and reruns
the same rules. A changed source hash or replayed request is rejected. An
interruption or output failure can leave `correction.json` in `prepared`,
`project_saved` or `incomplete` state: inspect the preserved before/after project
and current source, then reconcile explicitly. The tool does not blindly roll
back later work or replay a partially completed operation.

## Contracts and implementation boundaries

`workbench/review.py` contains bounded package reading, findings and pure rules;
`review_changes.py` handles proposals, guards and operation journals;
`review_cli.py` adapts argparse; `review_demo.py` generates deliberate defects and
portable evidence. `web/src/review-view.js` presents saved results without write
access. There is no new server, database or runtime dependency.

Finding keys use project, rule/version, stage, stable part ID and field.
Occurrences also bind the exact package/current-source hashes and observed
evidence. Reports are deterministically sorted and hashed. Canonical project
digests are distinct from original file and archive byte hashes. Hashes establish
content identity, not authentication or a tamper-proof approval record.

Review results and dispositions are separate: historical failures remain failures.
The demo's `resolutions.json` links them to passing results on the replacement
package. It does not rewrite the original archive. New demo executions have a
new correction timestamp in their copied project's history; reports are stable
for identical inputs, while a newly created correction has its own source hash.

ZIP imports cap compressed/uncompressed content at 32 MiB and 256 members and
reject unsafe names, duplicate entries and symbolic links. JSON duplicate keys
and non-finite numbers are invalid. CAD audit errors or required fixes fail the
supported outline check. Original bytes are never repaired in place. Artifact
text is rendered as text and SVG companions use image embedding, which disables
SVG scripts and external resources.

The current drawing tolerance is **0.001 inch**, a serialization/demo comparison
setting. Piece counts are compared exactly. Stock quantities, cut-part counts,
area and backing length are never substituted for one another. Field readiness
still comes from sourced project records and independent physical verification.

PDF/OCR, arbitrary CAD ingestion, browser writes, multiple reviewers, native CAD
adapters, selective regeneration and evaluated agent tools remain later work in
the [program plan](../../../docs/stir-fry-workplan.md).
