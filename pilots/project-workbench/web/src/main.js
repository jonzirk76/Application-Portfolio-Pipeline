import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { siteFromReport, initialScenario, tipAt, candidateStudy, radialReachFits, pipeDepth, cavityAssembly, panelStiffeners } from './model.js';
import { setupCutView } from './cuts-view.js';
import { setupReviewView } from './review-view.js';
import './style.css';

const $ = id => document.getElementById(id);
const inch = n => `${Number(n.toFixed(3))}″`;
const area = n => n == null ? 'TBD' : `${n.toFixed(3)} ft²`;

async function start() {
  const params = new URLSearchParams(location.search);
  const demo = params.get('review') === 'demo';
  const selectedCase = params.get('case') ?? 'csv';
  if (demo && !['clean', 'stale', 'csv', 'dxf', 'integrity', 'corrected'].includes(selectedCase)) throw new Error('Unknown review case');
  const dataBase = demo ? `./data/review-demo/${selectedCase}/` : './data/';
  for (const link of document.querySelectorAll('a[href^="./data/"]')) link.setAttribute('href', link.getAttribute('href').replace('./data/', dataBase));
  const response = await fetch(`${dataBase}report.json`, { cache: 'no-store' });
  if (!response.ok) throw new Error('The field record could not be loaded. Run npm run prepare:data.');
  const report = await response.json();
  setupCutView(report, dataBase);
  const site = siteFromReport(report);
  const state = initialScenario(site);
  $('source').textContent = `Field record r${site.revision} · ${site.sourceHash.slice(0, 10)}`;
  if (demo) {
    $('source').textContent = `SYNTHETIC review demo · r${site.revision} · ${site.sourceHash.slice(0, 10)}`;
    document.querySelector('h1').textContent = 'Garage package review';
  }
  $('repair-size').textContent = `${inch(site.width)} × ${inch(site.height)}`;
  $('field-state').textContent = report.project.site_conditions?.find(c => c.id === 'post-cutback-survey' && c.status !== 'superseded')
    ? 'Initial cutback complete. New opening measurements await rasping; this view retains the earlier planning dimensions and reference edges.' : site.deferredSides ? 'Rasping complete. Two rectangular boards around an 8-inch-high full-width band; no side infill now. Temporary cover uses the left backer and right stud; permanent access remains undecided.' : site.smallAccess ? 'Rasping complete. Coverage target 12½″ × 38″; access target 8″ × 8″. Position and knuckle fit remain provisional; final cover TBD.' : '';
  $('gross-area').textContent = area(site.width * site.height / 144);
  if (site.backingDesign?.layout === 'stacked_field_fit') {
    $('field-state').textContent += ' Backers cut and dry-fitted: 35″ left / 11″ header, 3½″ faces. Header exposes 1⅜″. Coverage height and bottom registration need rechecking; no screw-fastening reported.';
  }
  $('backing-run').textContent = `${inch(site.width + site.height)} reference`;
  $('pivot-x').value = state.pivotX;
  $('pivot-z').value = state.pivotZ;
  $('opening-y').value = state.opening.y;
  $('opening-x').value = state.opening.x;
  $('candidate').checked = state.candidate;
  $('before-cut').closest('label').hidden = !site.singlePanel;
  $('opening-width').closest('details').hidden = site.deferredSides;
  $('stiffeners').closest('label').hidden = !site.stiffenerDesign;
  $('stiffener-setback').closest('label').hidden = !site.stiffenerDesign;
  $('stiffener-status').hidden = !site.stiffenerDesign;
  $('stiffeners').checked = state.stiffeners;
  $('stiffener-setback').value = state.stiffenerSetback;
  $('opening-y').max = site.height;
  if (site.smallAccess) {
    $('infill').closest('label').hidden = true;
    $('infill').closest('details').open = true;
  }
  $('opening-width').value = state.opening.width;
  $('opening-height').value = state.opening.height;
  $('overlap').value = state.opening.overlap;
  if (site.panelRegistered) $('position-notes').textContent = 'Valve X follows the confirmed 3″ offset from stud side plus 1½″ panel landing. Pivot height follows the 19½″ down-tip reference minus 3½″ reach, using the current top as the provisional panel-top datum. Position remains editable for study. Pipe profiles, member depths and grip space remain schematic. Cover overlap is an unsaved example; final cover cuts and fasteners remain TBD.';
  if (site.backingDesign?.layout === 'stacked_field_fit') $('position-notes').textContent += ' Stacked backers use the reported cuts and header exposure against the retained provisional coverage top. Their bottom datum is derived. Pipe depth is illustrative: no-contact is reported, but the actual air gap was not measured.';
  $('opening-width').max = site.studX;
  $('opening-x').max = site.studX;
  $('stud-landing').textContent = `${inch(site.studLanding)} ${site.studLandingStatus ?? 'unmodeled'}; ${inch(site.studX)} clear to stud side`;
  $('top-pipe-reference').textContent = site.topPipeY == null
    ? (site.smallAccess ? 'Old edge reference; new location TBD' : 'Elevation reference not recorded')
    : site.backingDesign ? `Top tangent ≈ ${inch(site.height-site.topPipeY)} below panel top; elbow/left run and backing are provisional`
      : `Top tangent ≈ ${inch(site.currentTop - site.topPipeY)} below recorded full-hole top; y ≈ ${inch(site.topPipeY)}`;
  const closingHours = ((site.closedClock - site.openClock) * (site.clockwise ? 1 : -1) + 12) % 12;
  const travel = closingHours * 30;
  $('angle').max = travel;

  const viewport = $('viewport');
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.7));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  const canvas = renderer.domElement;
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', 'Three-dimensional garage repair study. Use the view buttons and handle slider for keyboard controls.');
  viewport.prepend(canvas);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#e7ece2');
  const camera = new THREE.PerspectiveCamera(39, 1, 0.1, 350);
  const controls = new OrbitControls(camera, canvas);
  controls.target.set(3.5, 17.5, 0);
  controls.enableDamping = true;
  controls.minDistance = 8;
  controls.maxDistance = 125;
  controls.maxPolarAngle = Math.PI * 0.94;
  scene.add(new THREE.HemisphereLight('#fff9e9', '#8c9b83', 1.45));
  const sun = new THREE.DirectionalLight('#fff5dc', 2.1);
  sun.position.set(-15, 55, 35);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -35, right: 35, top: 40, bottom: -30, near: 1, far: 150 });
  sun.shadow.bias = -0.0003;
  scene.add(sun);
  const fill = new THREE.DirectionalLight('#c9dfeb', 1.1);
  fill.position.set(25, 20, -25);
  scene.add(fill);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(110, 100),
    new THREE.MeshStandardMaterial({ color: '#d2d9c9', roughness: 1 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, -2, 5);
  floor.receiveShadow = true;
  scene.add(floor);
  const grid = new THREE.GridHelper(90, 45, '#bbc8b2', '#cad3c1');
  grid.position.set(0, -1.99, 0);
  scene.add(grid);

  const palette = {
    wall: new THREE.MeshStandardMaterial({ color: '#e1e2d4', roughness: 0.94 }),
    patch: new THREE.MeshStandardMaterial({ color: '#e5cf9c', roughness: 0.92 }),
    patchSecond: new THREE.MeshStandardMaterial({ color: '#d8bd86', roughness: 0.92 }),
    cover: new THREE.MeshStandardMaterial({ color: '#eddfbb', roughness: 0.9 }),
    wood: new THREE.MeshStandardMaterial({ color: '#aa8b5f', roughness: 0.92 }),
    backing: new THREE.MeshStandardMaterial({ color: '#c98b45', roughness: 0.8 }),
    stiffener: new THREE.MeshStandardMaterial({ color: '#aa91bc', roughness: 0.9 }),
    copper: new THREE.MeshStandardMaterial({ color: '#bd8059', metalness: 0.66, roughness: 0.4 }),
    brass: new THREE.MeshStandardMaterial({ color: '#9c864c', metalness: 0.65, roughness: 0.4 }),
    handle: new THREE.MeshStandardMaterial({ color: '#f6f5e9', roughness: 0.48 }),
    steel: new THREE.MeshStandardMaterial({ color: '#97a39c', metalness: 0.8, roughness: 0.3 }),
    slot: new THREE.MeshStandardMaterial({ color: '#35463e', roughness: 0.8 }),
    context: new THREE.MeshStandardMaterial({ color: '#89948b', roughness: 0.9, transparent: true, opacity: 0.09, depthWrite: false }),
    pvc: new THREE.MeshStandardMaterial({ color: '#c3c8bd', roughness: 0.9, transparent: true, opacity: 0.22, depthWrite: false }),
    sweep: new THREE.MeshBasicMaterial({ color: '#41856f', transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false }),
  };
  let model = new THREE.Group();
  scene.add(model);
  let labels = [];
  let handleGroup;
  let coverGroup;
  const ghostColor = '#8e917d';

  function label(text, position, assumed = false) {
    const element = document.createElement('span');
    element.className = `scene-label${assumed ? ' assumed' : ''}`;
    element.textContent = text;
    $('labels').append(element);
    const priority = text.startsWith('Pivot') ? 0 : text.startsWith('Repair study') ? 1 :
      text.startsWith('Removable cover') || text.startsWith('4½') ? 2 : text.startsWith('Cavity datum') ? 3 : assumed ? 6 : 4;
    labels.push({ element, position: new THREE.Vector3(...position), priority });
  }
  function outline(geometry, position, color = ghostColor, target = model) {
    const edges = new THREE.EdgesGeometry(geometry, 25);
    const material = new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.65 });
    const line = new THREE.LineSegments(edges, material);
    line.userData.ownedMaterial = true;
    line.position.set(...position);
    target.add(line);
    return line;
  }
  function box(w, h, d, x, y, z, material, edges = false, target = model) {
    const geometry = new THREE.BoxGeometry(w, h, d);
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = !material.transparent;
    mesh.receiveShadow = true;
    target.add(mesh);
    if (edges) outline(geometry, [x, y, z], ghostColor, target);
    return mesh;
  }
  function cylinder(radius, height, position, material, target = model) {
    const mesh = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, height, 28), material);
    mesh.position.set(...position);
    mesh.castShadow = !material.transparent;
    target.add(mesh);
    return mesh;
  }
  function screwHead(x, y, z, target = model) {
    // Symbols for exposed heads only: positions/counts are not a fastening plan.
    const head = cylinder(0.095, 0.035, [x, y, z], palette.steel, target);
    head.rotation.x = Math.PI / 2;
    box(0.13, 0.018, 0.01, x, y, z + 0.02, palette.slot, false, target);
    box(0.018, 0.13, 0.01, x, y, z + 0.02, palette.slot, false, target);
  }
  function repairBoard(panel, material) {
    const shape = new THREE.Shape(panel.points.map(([x, y]) => new THREE.Vector2(x, y)));
    if (!state.beforeCut) for (const hole of panel.holes ?? []) {
      shape.holes.push(new THREE.Path(hole.map(([x, y]) => new THREE.Vector2(x, y))));
    }
    const geometry = new THREE.ExtrudeGeometry(shape, { depth: site.thickness, bevelEnabled: false });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.z = -site.thickness;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.name = `${panel.name} removable repair board`;
    model.add(mesh);
    outline(geometry, [0, 0, -site.thickness], '#9d8056');
    const xs = panel.points.map(p => p[0]), ys = panel.points.map(p => p[1]);
    const margin = Math.min(0.45, panel.blank.width / 4, panel.blank.height / 4);
    for (const x of [Math.min(...xs) + margin, Math.max(...xs) - margin]) {
      for (const y of [Math.min(...ys) + margin, Math.max(...ys) - margin]) {
        if (site.lPair && ((panel.name.startsWith('Lower') && x > state.opening.x && y > state.opening.y) ||
            (panel.name.startsWith('Upper') && x < state.opening.x + state.opening.width && y < state.opening.y + state.opening.height))) continue;
        screwHead(x, y, 0.025);
      }
    }
  }
  function line(points, color = '#4f7a68', dashed = false) {
    const geometry = new THREE.BufferGeometry().setFromPoints(points.map(pt => new THREE.Vector3(...pt)));
    const material = dashed ? new THREE.LineDashedMaterial({ color, dashSize: 0.35, gapSize: 0.24 }) : new THREE.LineBasicMaterial({ color });
    const object = new THREE.Line(geometry, material);
    object.userData.ownedMaterial = true;
    if (dashed) object.computeLineDistances();
    model.add(object);
    return object;
  }
  function disposeModel() {
    model.traverse(object => {
      object.geometry?.dispose();
      if (object.userData.ownedMaterial) object.material.dispose();
    });
    scene.remove(model);
    model = new THREE.Group();
    scene.add(model);
    $('labels').replaceChildren();
    labels = [];
  }

  function build() {
    disposeModel();
    const W = site.width, H = site.height, T = site.thickness;
    // Finished wall face z=0. The surrounding board is schematic extent only.
    box(12, H + 6, T, -6, H / 2 + 1, -T / 2, palette.wall);
    box(5, H + 6, T, W + 2.5, H / 2 + 1, -T / 2, palette.wall);
    box(W, 4, T, W / 2, H + 2, -T / 2, palette.wall);
    box(W, 2, T, W / 2, -1, -T / 2, palette.wall);
    const study = candidateStudy(site, state.opening);
    const cavity = cavityAssembly(site, state.pivotX);
    if (state.candidate && study.valid) {
      if (state.boards && study.assembly.valid) {
        study.assembly.panels.forEach((panel, i) => repairBoard(panel, i ? palette.patchSecond : palette.patch));
        label(site.singlePanel ? (state.beforeCut ? 'Intact panel · opening marked only' : 'Single repair panel · small access') : site.lPair ? 'Two L-shaped repair boards · small access' : 'Rectangular repair boards · sides later', [W / 2, H - 3, 0.1]);
      }
      if (site.singlePanel && state.beforeCut && state.boards) {
        const o = state.opening, a = site.cutting.finish_allowance_per_edge;
        for (const [inset, color] of [[0, '#27564a'], [a, '#b45234']]) {
          line([[o.x+inset,o.y+inset,.035], [o.x+o.width-inset,o.y+inset,.035],
            [o.x+o.width-inset,o.y+o.height-inset,.035], [o.x+inset,o.y+o.height-inset,.035],
            [o.x+inset,o.y+inset,.035]], color, true);
        }
      }
      const ribs = panelStiffeners(site, state.opening, state.stiffenerSetback);
      if (state.stiffeners && ribs.valid) {
        for (const r of ribs.pieces) {
          const mesh = box(r.width, r.height, r.depth, r.x+r.width/2, r.y+r.height/2, r.z, palette.stiffener, true);
          mesh.name = r.id;
        }
        const o = state.opening, reserveBottom = o.y-ribs.verticalBuffer, reserveTop = o.y+o.height+ribs.verticalBuffer;
        line([[o.x, reserveBottom, -T-.02], [o.x+o.width, reserveBottom, -T-.02],
          [o.x+o.width, reserveTop, -T-.02], [o.x, reserveTop, -T-.02], [o.x, reserveBottom, -T-.02]], '#73528b', true);
        label('Panel ribs · offset from opening; attachment TBD', [W/2, reserveBottom-2, -T], true);
      }
      if (state.infill) {
        for (const r of study.laterPieces) box(r.width, r.height, T,
          r.x + r.width / 2, r.y + r.height / 2, -T / 2, palette.patch, true);
      }
      // Proposed supports: keep the left crossing open and catch the top corners.
      if (cavity) {
        for (const [name, b] of [['Short left backer', cavity.left], ['Top header backer', cavity.header]]) {
          const mesh = box(b.width, b.height, b.depth, b.x+b.width/2, b.y+b.height/2, b.z, palette.backing, true);
          mesh.name = name;
        }
        const stacked = site.backingDesign.layout === 'stacked_field_fit';
        label(stacked ? '35″ side backer · dry fit' : 'Left backer stops below pipe crossing', [0, cavity.left.y+cavity.left.height-1, -T], true);
        label(stacked ? '11″ header on side backer · dry fit' : 'Header above pipe · top corner support', [site.studX/2, cavity.header.y+cavity.header.height/2, -T], true);
      } else {
        box(2.5, H, 0.75, 0, H / 2, -T - 0.375, palette.backing, true);
        if (site.topHeaderPlanned) {
        // A reference line only: header section/placement must be chosen around the pipe.
        line([[0, H, -T], [W, H, -T]], '#b28243', true);
        label('Top header planned · size / position TBD', [W / 2, H + 3.2, -T]);
        } else box(W, 2.5, 0.75, W / 2, H, -T - 0.375, palette.backing, true);
        label(site.smallAccess ? 'Left backer · repair board support' : 'Shared left backer · repair boards + cover', [-1.1, 28, -T], true);
      }
    } else {
      const existingLeft = site.currentLeft;
      if (existingLeft > 0) box(existingLeft, H, T, existingLeft / 2, H / 2, -T / 2, palette.wall);
      if (site.studLanding > 0) box(site.studLanding, H, T,
        site.studX + site.studLanding / 2, H / 2, -T / 2, palette.wall);
    }
    // Existing members: location is reported; member depth and footer height are schematic.
    const studWidth = site.panelRegistered ? Math.max(0.25, site.studLanding) : 1.5;
    box(studWidth, H + 3, 3.5, site.studX + studWidth / 2, H / 2, -T - 1.75, palette.wood, true);
    box(site.studX + 1.5, 1.5, 3.5, (site.studX + 1.5) / 2, -0.75, -T - 1.75, palette.wood, true);
    label('Right stud · retained', [site.studX + 1.4, H - 4, -T]);
    line([[0, 0, 0.06], [W, 0, 0.06], [W, H, 0.06], [0, H, 0.06], [0, 0, 0.06]], '#b28243', true);
    line([[0, 0, -site.cavity], [W, 0, -site.cavity], [W, H, -site.cavity], [0, H, -site.cavity], [0, 0, -site.cavity]], '#96a995', true);
    line([[0, H, 0], [0, H, -site.cavity]], '#5d8573');
    label(`Repair study · ${inch(W)} × ${inch(H)}`, [W / 2, H + 1.6, 0]);
    label('Cavity datum −4 3/16″', [2.3, 32, -site.cavity]);
    label('Laundry room beyond', [3, H - 0.3, -site.cavity - 2]);
    if (site.topPipeY != null && !cavity) {
      // Elevation projection, not a pipe solid: depth, diameter and span are unmeasured.
      line([[0, site.topPipeY, 0.08], [site.studX, site.topPipeY, 0.08]], '#b16b40', true);
      label('Horizontal pipe top tangent · elevation only', [site.studX / 2, site.topPipeY - 0.8, 0.08]);
    }

    // Copper and valve profiles/depths are schematic; elevation/radial reach are sourced.
    if (cavity) {
      const p = cavity.pipe, R = p.bendRadius, k = 0.5522847498;
      const start = new THREE.Vector3(p.pivotX, p.centerY-R, p.z);
      const end = new THREE.Vector3(p.pivotX-R, p.centerY, p.z);
      const route = new THREE.CurvePath();
      route.add(new THREE.LineCurve3(new THREE.Vector3(p.pivotX, -0.5, p.z), start));
      route.add(new THREE.CubicBezierCurve3(start,
        new THREE.Vector3(p.pivotX, p.centerY-R+k*R, p.z),
        new THREE.Vector3(p.pivotX-R+k*R, p.centerY, p.z), end));
      route.add(new THREE.LineCurve3(end, new THREE.Vector3(p.leftX, p.centerY, p.z)));
      const pipe = new THREE.Mesh(new THREE.TubeGeometry(route, 128, p.radius, 12, false), palette.copper);
      pipe.name = 'Copper riser with upper elbow and leftward wall run';
      pipe.castShadow = true;
      model.add(pipe);
      label('Elbow turns left into wall · profile/depth schematic', [p.pivotX-R-2, p.top-1, p.z], true);
    } else cylinder(0.3125, H + 1, [state.pivotX, H / 2, -1.55], palette.copper);
    const bodyZ = cavity ? cavity.pipe.z : -1.55;
    cylinder(0.57, 2.8, [state.pivotX, site.pivotY, bodyZ], palette.brass);
    const stem = cylinder(0.2, Math.abs(state.pivotZ - bodyZ) || 0.05,
      [state.pivotX, site.pivotY, (bodyZ + state.pivotZ) / 2], palette.brass);
    stem.rotation.x = Math.PI / 2;
    handleGroup = new THREE.Group();
    handleGroup.position.set(state.pivotX, site.pivotY, state.pivotZ);
    model.add(handleGroup);
    const lever = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, site.radius - 0.44, 4, 16), palette.handle);
    lever.scale.z = 0.38;
    lever.position.y = -site.radius / 2;
    lever.castShadow = true;
    handleGroup.add(lever);
    const bolt = cylinder(0.19, 0.21, [0, 0, 0.06], palette.steel, handleGroup);
    bolt.rotation.x = Math.PI / 2;
    label(`${site.smallAccess && !site.registeredPivot ? 'Example pivot' : 'Pivot'} · ${inch(H - site.pivotY)} below panel top`, [state.pivotX + 0.4, site.pivotY + 1.7, state.pivotZ]);
    if (state.sweep) {
      const shape = new THREE.Shape();
      shape.moveTo(state.pivotX, site.pivotY);
      for (let i = 0; i <= 72; i++) {
        const pt = tipAt(site, state, i / 72);
        shape.lineTo(pt.x, pt.y);
      }
      shape.closePath();
      const reach = new THREE.Mesh(new THREE.ShapeGeometry(shape), palette.sweep);
      reach.position.z = state.pivotZ - 0.1;
      model.add(reach);
      const points = Array.from({ length: 73 }, (_, i) => {
        const p = tipAt(site, state, i / 72);
        return [p.x, p.y, p.z + 0.03];
      });
      line(points, '#31765f');
    }

    coverGroup = new THREE.Group();
    model.add(coverGroup);
    if (state.candidate && study.valid && state.cover) {
      const { x, y, width: w, height: h } = study.cover;
      box(w, h, T, x + w / 2, y + h / 2, T / 2 + 0.04,
        palette.cover, true, coverGroup);
      // Left screws use the shared backer; right screws land on the stud face.
      // The sections and symbolic head positions still need a field fastening detail.
      if (!site.smallAccess && study.coverOverlap > 0) for (const sx of [0, site.studX + Math.min(0.75, study.coverOverlap / 2)]) {
        for (const sy of [y + h * 0.25, y + h * 0.75]) screwHead(sx, sy, T + 0.065, coverGroup);
      }
      label(site.smallAccess ? 'Example cover · attachments TBD' : 'Removable cover · left backer / right stud', [x + w / 2, y + h + 0.8, T + state.pull]);
    }
    if (state.context) {
      // The corner is perpendicular. Its extents are a reference proxy, not a surveyed masonry solid.
      box(0.6, H + 6, 16, site.panelRegistered ? W + 0.3 : site.studX + 1.8, H / 2 + 1, 3.8, palette.context, true);
      label('Perpendicular block wall · schematic', [site.studX + 2.2, 31, 8], true);
      const existingLeft = site.currentLeft;
      const sinkRight = existingLeft - site.sinkGap;
      box(10, 25, 9, sinkRight - 5, 12.5, 4.5, palette.context, true);
      label('Slop sink · schematic profile', [sinkRight - 4, 26.2, 8], true);
      line([[sinkRight, 28, 0.1], [existingLeft, 28, 0.1]], '#5d8573');
      label('2¼″ to current hole edge', [(sinkRight + existingLeft) / 2, 29.5, 0.1]);
      const pipeX = site.studX - 1, depth = pipeDepth(site, state.pipeRadius), pipeZ = depth.center;
      cylinder(state.pipeRadius * 0.775, 23, [pipeX, 11.5, pipeZ], palette.pvc);
      cylinder(state.pipeRadius, 3, [pipeX, site.pivotY, pipeZ], palette.pvc);
      label('Right pipe · profile / X schematic', [pipeX + 1, 24, pipeZ + 1], true);
      line([[pipeX + state.pipeRadius + 0.5, site.pivotY, -T],
        [pipeX + state.pipeRadius + 0.5, site.pivotY, depth.near]], '#5d8573');
      label('4½″ clear · stud face to near tangent', [pipeX + state.pipeRadius + 0.9, site.pivotY - 1.8, depth.near]);
    }
    updatePose();
    updateReadouts(study);
  }

  function updatePose() {
    const fraction = state.angle / travel;
    const angle = Math.PI - (site.openClock + (site.clockwise ? 1 : -1) * closingHours * fraction) * Math.PI / 6;
    if (handleGroup) handleGroup.rotation.z = angle;
    if (coverGroup) coverGroup.position.z = state.pull;
    $('angle-output').textContent = state.angle === 0 ? 'Open · 6 o’clock' : state.angle === travel ? 'Closed · 9 o’clock' : `${state.angle}° toward closed`;
    $('pull-output').textContent = inch(state.pull);
  }
  function updateReadouts(study) {
    $('candidate-controls').hidden = !state.candidate;
    $('mode-label').textContent = state.candidate ? (site.singlePanel ? (state.beforeCut ? 'Single panel · before opening cut' : 'Single panel · finished opening study') : site.lPair ? 'L-shaped repair · provisional position' : site.deferredSides ? 'Rectangular repair · full-width access band' : 'Candidate · unsaved study') : 'Coverage envelope · rectangular approximation';
    $('fixed-area').textContent = state.candidate && study.valid ? area(study.fixedArea) : 'TBD';
    $('cover-area').textContent = state.candidate && study.valid && ((!site.smallAccess && !site.deferredSides) || state.cover) ? area(study.coverArea) : 'TBD';
    $('infill-area').textContent = state.candidate && study.valid ? area(study.laterArea) : 'TBD';
    $('initial-opening').textContent = state.candidate && study.valid
      ? `${inch(study.initialOpening.width)} × ${inch(study.initialOpening.height)}` : 'TBD';
    const assembly = state.candidate && study.valid && study.assembly.valid ? study.assembly : null;
    $('blank-area').textContent = assembly ? area(assembly.blankArea + ((site.smallAccess || site.deferredSides) && !state.cover ? 0 : study.coverArea)) : 'TBD';
    $('panel-blanks').textContent = assembly
      ? `Illustrative blanks: ${assembly.panels.map(p => `${p.name.toLowerCase()} ${inch(p.blank.width)} × ${inch(p.blank.height)}`).join('; ')}; example cover ${inch(study.cover.width)} × ${inch(study.cover.height)}. ${site.deferredSides ? 'Straight rectangular cuts; no side infill now. Future side backing/infill await permanent access design.' : site.singlePanel ? 'Handle as an intact blank; internal opening is cut after attachment. Final cover TBD.' : site.lPair ? 'L-shaped notch cuts follow opening position; final cover TBD.' : 'Later sides may use suitable offcuts; none are inventoried.'} Not a selected cutting plan.`
      : 'Enable a candidate to explore rectangular repair boards and the full-width cover.';
    const status = $('candidate-status');
    const reachFits = study.valid && radialReachFits(site, {
      ...state, opening: state.infill ? state.opening : study.initialOpening,
    });
    status.classList.toggle('error', !study.valid || !reachFits);
    if (!study.valid) status.textContent = study.reason;
    else {
      status.textContent = reachFits
        ? `At the assumed stem position, radial lever travel stays inside ${site.smallAccess ? 'the current small access opening' : state.infill ? 'the later narrowed opening' : 'the initial full-width opening'}. Hand/tool clearance and field fit remain unverified.`
        : 'This candidate cuts across the modeled radial lever travel. Enlarge or reposition it before a field trial.';
      status.textContent += site.smallAccess ? ` Right of pivot to opening edge: ${inch(state.opening.x + state.opening.width - state.pivotX)} in the current study. Knuckle/grip fit requires a physical trial; cover and attachments TBD.` : ' Cover spans the shared left backer and existing right stud; attachment details remain provisional.';
      if (study.coverOverlap === 0) status.textContent += ' Add cover overlap to reach usable support landings.';
    }
    canvas.dataset.candidate = String(state.candidate);
    canvas.dataset.repairPanels = String(assembly && state.boards ? assembly.panels.length : 0);
    canvas.dataset.infill = String(state.infill);
    canvas.dataset.layout = site.singlePanel ? 'single_panel' : site.lPair ? 'two_l_panels' : 'top_bottom_deferred_sides';
    canvas.dataset.beforeCut = String(state.beforeCut);
    canvas.dataset.coverRight = study.valid ? String(study.cover.x+study.cover.width) : '';
    canvas.dataset.sidePieces = study.valid ? String(study.laterPieces.length) : '0';
    canvas.dataset.panelHoles = String(assembly && state.boards && !state.beforeCut ? assembly.panels.reduce((n,p) => n+(p.holes?.length ?? 0), 0) : 0);
    $('cut-stage-status').hidden = !site.singlePanel;
    $('cut-stage-status').textContent = state.beforeCut ? 'Layout preview: finished opening line in green, undersize cut guide in red. Intact-panel seating against the valve is unverified; this view does not establish clearance.' : 'Installed opening study. Trial the cardboard opening. Two handling options remain under review: attach intact then cut, or floor-cut with a temporary cover brace. Valve clearance, cutting paths and cover reinforcement are unverified.';
    canvas.dataset.pipeNear = String(site.pipeNear);
    canvas.dataset.pipeCenter = String(pipeDepth(site, state.pipeRadius).center);
    canvas.dataset.studX = String(site.studX);
    canvas.dataset.currentLeft = String(site.currentLeft);
    canvas.dataset.topPipeTangentY = site.topPipeY == null ? '' : String(site.topPipeY);
    const cavity = cavityAssembly(site, state.pivotX);
    canvas.dataset.elbowedPipe = String(!!cavity);
    canvas.dataset.leftBackerTop = cavity ? String(cavity.left.y+cavity.left.height) : '';
    canvas.dataset.leftBackerLength = cavity ? String(cavity.left.height) : '';
    canvas.dataset.leftBackerBottom = cavity ? String(cavity.left.y) : '';
    canvas.dataset.headerBottom = cavity ? String(cavity.header.y) : '';
    canvas.dataset.headerTopOverlap = cavity ? String(cavity.panelTopOverlap) : '';
    const ribs = panelStiffeners(site, state.opening, state.stiffenerSetback);
    canvas.dataset.panelStiffeners = String(state.candidate && study.valid && state.stiffeners && ribs.valid ? ribs.pieces.length : 0);
    $('stiffener-status').textContent = !site.stiffenerDesign ? '' : !ribs.valid ? ribs.reason
      : `${inch(ribs.verticalBuffer)} vertical cutting buffer above/below the opening in this study; future enlargement TBD. Ribs attach to the repair board(s), with attachment and crack resistance unverified. Hide repair boards to inspect them.`;
  }

  function setView(view) {
    const target = new THREE.Vector3(3.5, 17.5, 0);
    controls.target.copy(target);
    camera.up.set(0, 1, 0);
    const offset = view === 'front' ? new THREE.Vector3(0, 0, 69)
      : view === 'side' ? new THREE.Vector3(69, 0, 0.01) : new THREE.Vector3(33, 18, 60);
    camera.position.copy(target).add(offset);
    camera.lookAt(target);
    controls.update();
    document.querySelectorAll('[data-view]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.view === view)));
    canvas.dataset.view = view;
  }
  document.querySelectorAll('[data-view]').forEach(button => button.addEventListener('click', () => setView(button.dataset.view)));
  $('angle').addEventListener('input', event => { state.angle = Number(event.target.value); updatePose(); });
  $('pull').addEventListener('input', event => { state.pull = Number(event.target.value); build(); });
  for (const key of ['candidate', 'sweep', 'context', 'cover', 'boards', 'infill', 'stiffeners']) {
    $(key).addEventListener('change', event => { state[key] = event.target.checked; build(); });
  }
  $('before-cut').addEventListener('change', event => { state.beforeCut = event.target.checked; build(); });
  $('stiffener-setback').addEventListener('input', event => {
    state.stiffenerSetback = event.target.value === '' ? NaN : Number(event.target.value);
    build();
  });
  $('notes').addEventListener('change', event => {
    state.notes = event.target.checked;
    $('labels').hidden = !state.notes;
  });
  $('pipe-radius').addEventListener('input', event => {
    const radius = Number(event.target.value);
    if (Number.isFinite(radius) && radius > 0 && radius <= 12) { state.pipeRadius = radius; build(); }
  });
  const inputs = { 'opening-width': 'width', 'opening-height': 'height', 'opening-x': 'x', 'opening-y': 'y', overlap: 'overlap' };
  for (const [id, key] of Object.entries(inputs)) $(id).addEventListener('input', event => {
    state.opening[key] = event.target.value === '' ? NaN : Number(event.target.value);
    build();
  });
  for (const [id, key] of [['pivot-x', 'pivotX'], ['pivot-z', 'pivotZ']]) $(id).addEventListener('input', event => {
    const value = Number(event.target.value);
    if (event.target.value !== '' && Number.isFinite(value) && Math.abs(value) <= 100) {
      state[key] = value; build();
    }
  });
  new ResizeObserver(() => {
    const { width, height } = viewport.getBoundingClientRect();
    if (!width || !height) return;
    renderer.setSize(width, height);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  }).observe(viewport);
  function frame() {
    if ($('panel-model').hidden) { requestAnimationFrame(frame); return; }
    controls.update();
    renderer.render(scene, camera);
    const placed = [];
    const compact = viewport.clientWidth < 600;
    for (const item of [...labels].sort((a, b) => a.priority - b.priority)) {
      const projected = item.position.clone().project(camera);
      let visible = state.notes && placed.length < (compact ? 3 : 6) && projected.z >= -1 && projected.z <= 1 &&
        Math.abs(projected.x) <= 1 && Math.abs(projected.y) <= 1;
      item.element.hidden = !visible;
      if (visible) {
        const w = item.element.offsetWidth, h = item.element.offsetHeight;
        const x = Math.max(w / 2 + 8, Math.min(viewport.clientWidth - w / 2 - 8,
          (projected.x + 1) * viewport.clientWidth / 2));
        const y = (1 - projected.y) * viewport.clientHeight / 2;
        const bounds = { left: x - w / 2, right: x + w / 2, top: y - h / 2, bottom: y + h / 2 };
        visible = !placed.some(b => bounds.left < b.right + 8 && bounds.right > b.left - 8 &&
          bounds.top < b.bottom + 7 && bounds.bottom > b.top - 7);
        item.element.hidden = !visible;
        if (visible) {
          item.element.style.left = `${x}px`;
          item.element.style.top = `${y}px`;
          placed.push(bounds);
        }
      }
    }
    canvas.dataset.rendered = 'true';
    requestAnimationFrame(frame);
  }
  build();
  setView('perspective');
  let reviewHighlight;
  setupReviewView(report, dataBase, partId => {
    const piece = report.geometry.pieces.find(p => p.id === partId);
    if (reviewHighlight) { scene.remove(reviewHighlight); reviewHighlight.dispose(); }
    const bounds = new THREE.Box3(
      new THREE.Vector3(piece.x, piece.y, -site.thickness - .03),
      new THREE.Vector3(piece.x + piece.width, piece.y + piece.height, .08));
    reviewHighlight = new THREE.Box3Helper(bounds, '#df482c');
    reviewHighlight.name = `Saved canonical part: ${partId}`;
    scene.add(reviewHighlight);
    canvas.dataset.reviewPart = partId;
    canvas.dataset.reviewBounds = JSON.stringify({ x: piece.x, y: piece.y, width: piece.width, height: piece.height });
    setView('front');
  });
  $('loading').hidden = true;
  frame();
}

start().catch(error => {
  $('loading').hidden = false;
  $('loading').classList.add('error');
  $('loading').textContent = `The 3D view could not start: ${error.message}`;
  console.error(error);
});
