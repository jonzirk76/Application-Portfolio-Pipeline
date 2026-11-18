import { test } from 'node:test';
import assert from 'node:assert/strict';
import { siteFromReport, initialScenario, tipAt, candidateStudy, radialReachFits, pipeDepth } from '../src/model.js';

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
