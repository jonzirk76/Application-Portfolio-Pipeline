import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { siteFromReport, initialScenario, tipAt, candidateStudy, radialReachFits, pipeDepth } from './model.js';
import { setupCutView } from './cuts-view.js';
import './style.css';

const $ = id => document.getElementById(id);
const inch = n => `${Number(n.toFixed(3))}″`;
const area = n => `${n.toFixed(3)} ft²`;

async function start() {
  const response = await fetch('./data/report.json');
  if (!response.ok) throw new Error('The field record could not be loaded. Run npm run prepare:data.');
  const report = await response.json();
  setupCutView(report);
  const site = siteFromReport(report);
  const state = initialScenario(site);
  $('source').textContent = `Field record r${site.revision} · ${site.sourceHash.slice(0, 10)}`;
  $('repair-size').textContent = `${inch(site.width)} × ${inch(site.height)}`;
  $('gross-area').textContent = area(site.width * site.height / 144);
  $('backing-run').textContent = `${inch(site.width + site.height)} reference`;
  $('pivot-x').value = state.pivotX;
  $('pivot-z').value = state.pivotZ;
  $('opening-y').value = state.opening.y;
  $('opening-width').value = state.opening.width;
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
      for (const y of [Math.min(...ys) + margin, Math.max(...ys) - margin]) screwHead(x, y, 0.025);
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
    if (state.candidate && study.valid) {
      if (state.boards && study.assembly.valid) {
        study.assembly.panels.forEach((panel, i) => repairBoard(panel, i ? palette.patchSecond : palette.patch));
        label('Rectangular repair boards · sides later', [W / 2, H - 3, 0.1]);
      }
      if (state.infill) {
        for (const r of study.laterPieces) box(r.width, r.height, T,
          r.x + r.width / 2, r.y + r.height / 2, -T / 2, palette.patch, true);
      }
      // Illustrative backing sections, not a selected cut list.
      box(2.5, H, 0.75, 0, H / 2, -T - 0.375, palette.backing, true);
      box(W, 2.5, 0.75, W / 2, H, -T - 0.375, palette.backing, true);
      label('Shared left backer · repair boards + cover', [-1.1, 28, -T], true);
    } else {
      const existingLeft = W - site.currentWidth;
      if (existingLeft > 0) box(existingLeft, H, T, existingLeft / 2, H / 2, -T / 2, palette.wall);
    }
    // Existing members: location is reported; member depth and footer height are schematic.
    box(1.5, H + 3, 3.5, W + 0.75, H / 2, -T - 1.75, palette.wood, true);
    box(W + 1.5, 1.5, 3.5, W / 2 + 0.75, -0.75, -T - 1.75, palette.wood, true);
    label('Right stud · retained', [W + 1.4, H - 4, -T]);
    line([[0, 0, 0.06], [W, 0, 0.06], [W, H, 0.06], [0, H, 0.06], [0, 0, 0.06]], '#b28243', true);
    line([[0, 0, -site.cavity], [W, 0, -site.cavity], [W, H, -site.cavity], [0, H, -site.cavity], [0, 0, -site.cavity]], '#96a995', true);
    line([[0, H, 0], [0, H, -site.cavity]], '#5d8573');
    label(`Repair study · ${inch(W)} × ${inch(H)}`, [W / 2, H + 1.6, 0]);
    label('Cavity datum −4 3/16″', [2.3, 32, -site.cavity]);
    label('Laundry room beyond', [3, H - 0.3, -site.cavity - 2]);

    // Copper and valve profiles/depths are schematic; elevation/radial reach are sourced.
    cylinder(0.3125, H + 1, [state.pivotX, H / 2, -1.55], palette.copper);
    cylinder(0.57, 2.8, [state.pivotX, site.pivotY, -1.55], palette.brass);
    const stem = cylinder(0.2, Math.abs(state.pivotZ + 1.55) || 0.05,
      [state.pivotX, site.pivotY, (-1.55 + state.pivotZ) / 2], palette.brass);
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
    label(`Pivot · ${inch(H - site.pivotY)} below hole top`, [state.pivotX + 0.4, site.pivotY + 1.7, state.pivotZ]);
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
      if (study.coverOverlap > 0) for (const sx of [0, W + Math.min(0.75, study.coverOverlap / 2)]) {
        for (const sy of [y + h * 0.25, y + h * 0.75]) screwHead(sx, sy, T + 0.065, coverGroup);
      }
      label('Removable cover · left backer / right stud', [x + w / 2, y + h + 0.8, T + state.pull]);
    }
    if (state.context) {
      // The corner is perpendicular. Its extents are a reference proxy, not a surveyed masonry solid.
      box(0.6, H + 6, 16, W + 1.8, H / 2 + 1, 3.8, palette.context, true);
      label('Perpendicular block wall · schematic', [W + 2.2, 31, 8], true);
      const existingLeft = W - site.currentWidth;
      const sinkRight = existingLeft - site.sinkGap;
      box(10, 25, 9, sinkRight - 5, 12.5, 4.5, palette.context, true);
      label('Slop sink · schematic profile', [sinkRight - 4, 26.2, 8], true);
      line([[sinkRight, 28, 0.1], [existingLeft, 28, 0.1]], '#5d8573');
      label('2¼″ to current hole edge', [(sinkRight + existingLeft) / 2, 29.5, 0.1]);
      const pipeX = W - 1, depth = pipeDepth(site, state.pipeRadius), pipeZ = depth.center;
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
    $('mode-label').textContent = state.candidate ? 'Candidate · unsaved study' : 'Existing opening · rectangular approximation';
    $('fixed-area').textContent = state.candidate && study.valid ? area(study.fixedArea) : 'TBD';
    $('cover-area').textContent = state.candidate && study.valid ? area(study.coverArea) : 'TBD';
    $('infill-area').textContent = state.candidate && study.valid ? area(study.laterArea) : 'TBD';
    $('initial-opening').textContent = state.candidate && study.valid
      ? `${inch(study.initialOpening.width)} × ${inch(study.initialOpening.height)}` : 'TBD';
    const assembly = state.candidate && study.valid && study.assembly.valid ? study.assembly : null;
    $('blank-area').textContent = assembly ? area(assembly.blankArea + study.coverArea) : 'TBD';
    $('panel-blanks').textContent = assembly
      ? `Illustrative blanks: ${assembly.panels.map(p => `${p.name.toLowerCase()} ${inch(p.blank.width)} × ${inch(p.blank.height)}`).join('; ')}; cover ${inch(study.cover.width)} × ${inch(study.cover.height)}. Later sides may use suitable offcuts; none are inventoried. Not a selected cutting plan.`
      : 'Enable a candidate to explore rectangular repair boards and the full-width cover.';
    const status = $('candidate-status');
    const reachFits = study.valid && radialReachFits(site, {
      ...state, opening: state.infill ? state.opening : study.initialOpening,
    });
    status.classList.toggle('error', !study.valid || !reachFits);
    if (!study.valid) status.textContent = study.reason;
    else {
      status.textContent = reachFits
        ? `At the assumed stem position, radial lever travel stays inside ${state.infill ? 'the later narrowed opening' : 'the initial full-width opening'}. Hand/tool clearance and field fit remain unverified.`
        : 'This candidate cuts across the modeled radial lever travel. Enlarge or reposition it before a field trial.';
      status.textContent += ' Cover spans the shared left backer and existing right stud; attachment details remain provisional.';
      if (study.coverOverlap === 0) status.textContent += ' Add cover overlap to reach usable support landings.';
    }
    canvas.dataset.candidate = String(state.candidate);
    canvas.dataset.repairPanels = String(assembly && state.boards ? assembly.panels.length : 0);
    canvas.dataset.infill = String(state.infill);
    canvas.dataset.pipeNear = String(site.pipeNear);
    canvas.dataset.pipeCenter = String(pipeDepth(site, state.pipeRadius).center);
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
  for (const key of ['candidate', 'sweep', 'context', 'cover', 'boards', 'infill']) {
    $(key).addEventListener('change', event => { state[key] = event.target.checked; build(); });
  }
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
      let visible = placed.length < (compact ? 3 : 6) && projected.z >= -1 && projected.z <= 1 &&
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
  $('loading').hidden = true;
  frame();
}

start().catch(error => {
  $('loading').hidden = false;
  $('loading').classList.add('error');
  $('loading').textContent = `The 3D view could not start: ${error.message}`;
  console.error(error);
});
