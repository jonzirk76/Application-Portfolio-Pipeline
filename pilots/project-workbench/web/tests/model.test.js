import { test } from 'node:test';
import assert from 'node:assert/strict';
import { siteFromReport, initialScenario, tipAt, candidateStudy, radialReachFits, pipeDepth, cavityAssembly, panelStiffeners } from '../src/model.js';

// Synthetic input: later field updates cannot silently rewrite expected dimensions.
const project = {
  revision: 1,
  measurements: { patch_width: { value: 9 }, patch_height: { value: 35 },
    drywall_thickness: { value: 0.625 }, opening_width: { value: null } },
  observations: Object.entries({
    'cavity-depth': 4.1875, 'valve-from-hole-top': 16, 'handle-pivot-to-tip': 3.5,
    'current-hole-width': 8.5, 'pipe-center-from-right-stud': 3,
    'sink-edge-gap': 2.25, 'stud-front-to-right-pipe': 4.5,
  }).map(([id, value]) => ({ id, value })),
  access: { handle_motion: { open_clock: 6, closed_clock: 9, rotation: 'clockwise' } },
};
const site = siteFromReport({ project, source_sha256: 'synthetic hash' });
const opening = { x: 1, y: 14, width: 7, height: 8, overlap: 1 };

test('reported clock motion retains its datums', () => {
  const state = initialScenario(site);
  assert.equal(site.cavity, 4.1875);
  assert.equal(site.pivotY, 19);
  const open = tipAt(site, state, 0), closed = tipAt(site, state, 1);
  assert.ok(Math.abs(open.x - state.pivotX) < 1e-9);
  assert.equal(open.y, 15.5);
  assert.ok(Math.abs(closed.y - 19) < 1e-9);
  assert.ok(Math.abs(closed.x - (state.pivotX - 3.5)) < 1e-9);
});

test('4.5 inch clear gap fixes the near tangent, not the far face or center', () => {
  assert.equal(site.pipeNear, 3.875);
  for (const radius of [1, 2, 3]) {
    const depth = pipeDepth(site, radius);
    assert.equal(depth.near + site.thickness, 4.5);
    assert.equal(depth.center - radius, depth.near);
    assert.equal(depth.far - depth.near, 2 * radius);
  }
  assert.deepEqual(pipeDepth(site, 2), { near: 3.875, center: 5.875, far: 7.875 });
  assert.throws(() => pipeDepth(site, NaN));
  assert.throws(() => pipeDepth(site, 0));
});

test('top pipe and valve keep current-hole elevations when proposed top cutback changes', () => {
  const p = structuredClone(project);
  p.measurements.patch_height.value = 37; // Proposed 2 inch upward extension, not a field fact.
  p.observations.push({ id: 'current-hole-height', value: 35 },
    { id: 'horizontal-pipe-top-gap', value: 1, reference_id: 'current-hole-height' });
  p.bom = [{ id: 'top-header-backer', required: 1 }];
  const updated = siteFromReport({ project: p, source_sha256: 'top reference' });
  assert.equal(updated.currentTop, 35);
  assert.equal(updated.topPipeY, 34); // TOP tangent; diameter/center/depth remain unknown.
  assert.equal(updated.pivotY, 19);
  assert.equal(updated.topHeaderPlanned, true);
  assert.equal(initialScenario(updated).opening.y, 14);
  p.observations.at(-1).reference_id = null;
  assert.equal(siteFromReport({ project: p }).topPipeY, null); // Unconfirmed datum is not located.
});

test('widened cutback includes stud landing without moving sink and pipe relative to old edges', () => {
  const p = structuredClone(project);
  p.measurements.patch_width.value = 12;
  p.measurements.opening_height = { value: 10 };
  p.repair_strategy = { right_stud_landing: { value: 1, status: 'proposed' } };
  const updated = siteFromReport({ project: p, source_sha256: 'updated hash' });
  const state = initialScenario(updated);
  assert.equal(updated.studX, 11);
  assert.equal(updated.currentLeft, 2.5);
  assert.equal(updated.currentLeft - updated.sinkGap, 0.25); // New left work overlaps sink.
  assert.equal(state.pivotX, 8);
  assert.equal(state.opening.height, 10);
  const result = candidateStudy(updated, state.opening);
  assert.equal(result.initialOpening.width, 11);
  assert.deepEqual(result.assembly.panels.map(p => p.blank), [{ width: 12, height: 14 }, { width: 12, height: 11 }]);
  assert.deepEqual(result.cover, { x: -1, y: 13, width: 13, height: 12 });
  assert.equal(result.fixedArea, 300 / 144);
  assert.equal(result.coverArea, 156 / 144);
  assert.equal(candidateStudy(updated, { ...state.opening, x: 1, width: 11 }).valid, false);
  p.repair_strategy.right_stud_landing.value = 12;
  assert.throws(() => siteFromReport({ project: p }));
});

test('initial rectangles and full-width cover have separate later infill area without mutating source', () => {
  const before = JSON.stringify(project);
  const result = candidateStudy(site, opening);
  assert.equal(result.valid, true);
  assert.equal(result.fixedArea, 243 / 144);
  assert.equal(result.coverArea, 110 / 144);
  assert.equal(result.laterArea, 16 / 144);
  assert.equal(result.fixedArea + result.laterArea, 259 / 144);
  assert.equal(result.assembly.blankArea + result.coverArea, 353 / 144);
  assert.deepEqual(result.cover, { x: -1, y: 13, width: 11, height: 10 });
  assert.deepEqual(result.assembly.panels.map(p => p.blank), [{ width: 9, height: 14 }, { width: 9, height: 13 }]);
  assert.deepEqual(result.initialOpening, { x: 0, y: 14, width: 9, height: 8 });
  assert.equal(JSON.stringify(project), before);
  assert.equal(project.measurements.opening_width.value, null);
});

test('changing later opening width/offset cannot change initial boards or cover', () => {
  const initial = candidateStudy(site, opening);
  for (const change of [{ x: 0, width: 9 }, { x: 3, width: 2 }, { x: 0, width: 7 }]) {
    const later = candidateStudy(site, { ...opening, ...change });
    assert.equal(later.valid, true);
    assert.deepEqual(later.assembly, initial.assembly);
    assert.deepEqual(later.cover, initial.cover);
    assert.equal(later.fixedArea, initial.fixedArea);
  }
  // Both initial panels are rectangles wholly outside the full-width access band.
  for (const panel of initial.assembly.panels) {
    assert.equal(panel.points.length, 4);
    const ys = panel.points.map(p => p[1]);
    assert.ok(Math.max(...ys) <= 14 || Math.min(...ys) >= 22);
  }
});

test('invalid candidates or missing upper/lower boards cannot produce quantities', () => {
  for (const change of [{ width: 20 }, { x: -1 }, { height: NaN }, { height: 0 }, { y: 0 }, { height: 21 }]) {
    const result = candidateStudy(site, { ...opening, ...change });
    assert.equal(result.valid, false);
    assert.equal(result.fixedArea, undefined);
  }
});

test('radial screen distinguishes full-width initial access from the later narrowed opening', () => {
  const state = initialScenario(site);
  assert.equal(radialReachFits(site, state), true);
  state.pivotX = 8.5;
  assert.equal(radialReachFits(site, state), false);
  assert.equal(radialReachFits(site, { ...state, opening: candidateStudy(site, opening).initialOpening }), true);
  state.opening.y = 15.5;
  state.pivotX = 6;
  assert.equal(radialReachFits(site, state), false); // touching leaves no spare margin
});

test('two L panels preserve the 8-inch void, distinguish blank and net area, and defer cover selection', () => {
  const p = structuredClone(project);
  p.repair_strategy = { layout: 'two_l_panels', right_stud_landing: { value: 1, status: 'proposed' } };
  p.measurements.patch_width.value = 12.5;
  p.measurements.patch_height.value = 38;
  p.measurements.opening_width = { value: 8 };
  p.measurements.opening_height = { value: 8 };
  p.mockup_study = { opening_x: 2.75, opening_y: 16.25 };
  const lSite = siteFromReport({ project: p });
  const state = initialScenario(lSite);
  assert.equal(state.candidate, true);
  assert.equal(lSite.registeredPivot, false);
  assert.equal(lSite.topPipeY, null);
  assert.equal(lSite.pivotY, 22);
  assert.equal(state.pivotX, 8.5);
  const result = candidateStudy(lSite, state.opening);
  assert.equal(result.valid, true);
  assert.deepEqual(result.initialOpening, { x: 2.75, y: 16.25, width: 8, height: 8 });
  assert.deepEqual(result.assembly.panels.map(p => p.blank), [{ width: 12.5, height: 24.25 }, { width: 12.5, height: 21.75 }]);
  assert.ok(result.assembly.panels.every(p => p.points.length === 6));
  assert.equal(result.fixedArea, 411/144);
  assert.equal(result.assembly.blankArea, 575/144);
  assert.equal(result.laterArea, 0);
  assert.equal(radialReachFits(lSite, state), true);
  assert.equal(state.opening.x+8-state.pivotX, 2.25);
  assert.equal(candidateStudy(lSite, { ...state.opening, x: 0 }).valid, false);
  p.observations.push({ id: 'valve-from-panel-top', value: 17 }, { id: 'valve-from-panel-right', value: 4 });
  const registered = siteFromReport({ project: p });
  assert.equal(registered.registeredPivot, true);
  assert.equal(registered.pivotY, 21);
  assert.equal(registered.pivotX, 8.5);
});

test('reported stacked backers use cut lengths and header exposure with a derived bottom datum', () => {
  const p = structuredClone(project);
  p.measurements.patch_width.value = 12.5;
  p.measurements.patch_height.value = 38;
  p.repair_strategy = { layout: 'top_bottom_deferred_sides', right_stud_landing: { value: 1.5 },
    backing_design: { layout: 'stacked_field_fit', pipe_top_gap: 1, pipe_radius: .3125,
      elbow_radius: 1, pipe_center_z: -2.1875, left_run_extension: 4, left_pipe_gap: 1,
      backer_width: 3.5, backer_thickness: 1, header_pipe_gap: .25, header_height: 3.5,
      left_length: 35, header_length: 11, header_panel_overlap: 1.375 } };
  const before = JSON.stringify(p);
  const s = siteFromReport({ project: p });
  const result = cavityAssembly(s, 8);
  assert.deepEqual([result.left.width, result.left.height, result.left.depth], [3.5, 35, 1]);
  assert.deepEqual([result.header.width, result.header.height, result.header.depth], [11, 3.5, 1]);
  assert.equal(result.panelTopOverlap, 1.375);
  assert.equal(result.header.y, result.left.y+result.left.height);
  assert.equal(result.left.y, 1.625); // Derived from retained 38-inch coverage, not a field measurement.
  assert.equal(JSON.stringify(p), before);
  p.measurements.patch_height.value = 39;
  const updated = cavityAssembly(siteFromReport({ project: p }), 8);
  assert.equal(updated.left.height, 35);
  assert.equal(updated.left.y, 2.625);
});

test('left-running elbow leaves a separate lower backer and upper corner header', () => {
  const p = structuredClone(project);
  p.measurements.patch_width.value = 12.5;
  p.measurements.patch_height.value = 38;
  p.repair_strategy = { layout: 'two_l_panels', right_stud_landing: { value: 1.5 },
    backing_design: { pipe_top_gap: 1, pipe_radius: .3125, elbow_radius: 1,
      pipe_center_z: -1.55, left_run_extension: 4, left_pipe_gap: 1,
      backer_width: 2.5, backer_thickness: .75, header_pipe_gap: .25, header_height: 2.5 } };
  const s = siteFromReport({ project: p });
  const result = cavityAssembly(s, 8);
  assert.equal(s.topPipeY, 37);
  assert.equal(result.pipe.centerY, 36.6875);
  assert.equal(result.pipe.bottomY, 36.375);
  assert.equal(result.pipe.leftX, -4);
  assert.equal(result.pipe.z, -1.55);
  assert.equal(result.left.height, 35.375);
  assert.equal(result.pipe.bottomY-result.left.height, 1);
  assert.equal(result.header.y-result.pipe.top, .25);
  assert.equal(result.header.width, 11); // Ends at stud side, rather than intersecting its solid.
  assert.equal(result.panelTopOverlap, .75);
  assert.ok(result.header.y+result.header.height > s.height);
  assert.equal(cavityAssembly(site, 8), null); // No invented supports on legacy records.
  p.repair_strategy.panel_stiffeners = { setback: 1, strip_width: 1.5, thickness: .375, perimeter_gap: .25 };
  const ribSite = siteFromReport({ project: p });
  const ribs = panelStiffeners(ribSite, { y: 16.25, height: 8 }, 1);
  assert.equal(ribs.valid, true);
  assert.equal(ribs.pieces.length, 2);
  assert.deepEqual(ribs.pieces.map(r => [r.width, r.height, r.y]), [[9.25,1.5,13.75], [9.25,1.5,25.25]]);
  assert.ok(Math.abs(ribs.modeledRiserClearance-.2375) < 1e-9);
  const moved = panelStiffeners(ribSite, { y: 16.25, height: 8 }, 1.5);
  assert.deepEqual(moved.pieces.map(r => r.y), [13.25,25.75]);
  assert.equal(panelStiffeners(ribSite, { y: 16.25, height: 8 }, 13).valid, false);
  assert.equal(panelStiffeners(ribSite, { y: 16.25, height: 8 }, NaN).valid, false);
  assert.equal(ribSite.stiffenerDesign.setback, 1); // Browser candidate cannot overwrite source.
});

test('single panel keeps one gross blank and a true opening without moving valve or datums', () => {
  const p = structuredClone(project);
  p.measurements.patch_width.value = 12.5;
  p.measurements.patch_height.value = 38;
  p.measurements.opening_width = { value: 8 };
  p.measurements.opening_height = { value: 8 };
  p.measurements.opening_x = { value: 2.25 };
  p.measurements.opening_y = { value: 16.25 };
  p.observations.push({ id: 'valve-from-panel-top', value: 16 }, { id: 'valve-from-panel-right', value: 4.5 });
  p.repair_strategy = { layout: 'single_panel', right_stud_landing: { value: 1.5 },
    access_cutting: { finish_allowance_per_edge: .0625 } };
  const before = JSON.stringify(p);
  const s = siteFromReport({ project: p });
  const state = initialScenario(s);
  assert.equal(s.singlePanel, true);
  assert.equal(s.lPair, false);
  assert.equal(state.candidate, true);
  assert.equal(state.beforeCut, false);
  assert.equal(s.pivotY, 22);
  assert.equal(state.pivotX, 8);
  const result = candidateStudy(s, state.opening);
  assert.equal(result.assembly.panels.length, 1);
  assert.deepEqual(result.assembly.panels[0].blank, { width: 12.5, height: 38 });
  assert.deepEqual(result.assembly.panels[0].holes, [[[2.25,16.25],[2.25,24.25],[10.25,24.25],[10.25,16.25]]]);
  assert.equal(result.assembly.blankArea, 475/144);
  assert.equal(result.fixedArea, 411/144);
  assert.equal(result.laterArea, 0);
  assert.equal(radialReachFits(s, state), true);
  const moved = candidateStudy(s, { ...state.opening, height: 10 });
  assert.equal(moved.assembly.blankArea, result.assembly.blankArea);
  assert.equal(moved.fixedArea, 395/144);
  assert.equal(candidateStudy(s, { ...state.opening, x: 0 }).valid, false);
  assert.equal(candidateStudy(s, { ...state.opening, width: .125 }).valid, false);
  assert.equal(JSON.stringify(p), before);
});

test('rectangular phase keeps panel datums, omits sides and covers the stud to the block wall', () => {
  const p = structuredClone(project);
  p.measurements.patch_width.value = 12.5;
  p.measurements.patch_height.value = 38;
  p.measurements.opening_width = { value: null };
  p.measurements.opening_x = { value: null };
  p.measurements.opening_height = { value: 8 };
  p.measurements.opening_y = { value: 16.25 };
  p.observations.push({ id: 'current-hole-height', value: 35 },
    { id: 'valve-from-panel-top', value: 16 }, { id: 'valve-from-panel-right', value: 4.5 });
  p.repair_strategy = { layout: 'top_bottom_deferred_sides', right_stud_landing: { value: 1.5 },
    cover_right_edge: 'repair_boundary', defer_side_infill_dimensions: true };
  const before = JSON.stringify(p);
  const s = siteFromReport({ project: p }), state = initialScenario(s);
  assert.equal(state.candidate, true);
  assert.equal(s.pivotY, 22); // Must not fall back to the older 35-inch-hole datum.
  assert.equal(state.pivotX, 8);
  assert.equal(s.currentLeft, 0); // Changing panel strategy must not shift context.
  const result = candidateStudy(s, state.opening);
  assert.equal(result.valid, true);
  assert.deepEqual(result.initialOpening, { x: 0, y: 16.25, width: 11, height: 8 });
  assert.deepEqual(result.assembly.panels.map(p => p.blank), [{ width: 12.5, height: 16.25 }, { width: 12.5, height: 13.75 }]);
  assert.ok(result.assembly.panels.every(p => p.points.length === 4 && !p.holes));
  assert.equal(result.fixedArea, 375/144);
  assert.equal(result.laterArea, null);
  assert.deepEqual(result.laterPieces, []);
  assert.deepEqual(result.cover, { x: -1, y: 15.25, width: 13.5, height: 10 });
  assert.equal(result.cover.x+result.cover.width, s.width);
  assert.equal(result.coverArea, 135/144);
  assert.equal(radialReachFits(s, { ...state, opening: result.initialOpening }), true);
  assert.equal(JSON.stringify(p), before);
});
