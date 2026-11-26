/** All lengths are inches. Scenario values never write back to the field record. */
export function siteFromReport(report) {
  const p = report.project;
  const lPair = p.repair_strategy?.layout === 'two_l_panels';
  const singlePanel = p.repair_strategy?.layout === 'single_panel';
  const smallAccess = lPair || singlePanel;
  const staged = p.repair_strategy?.layout === 'top_bottom_deferred_sides';
  const deferredSides = staged && p.repair_strategy?.defer_side_infill_dimensions === true;
  const panelRegistered = smallAccess || deferredSides;
  const observation = id => p.observations.find(o => o.id === id)?.value;
  const width = p.measurements.patch_width.value;
  const height = p.measurements.patch_height.value;
  const thickness = p.measurements.drywall_thickness.value;
  const required = [width, height, thickness, observation('cavity-depth'),
    observation('valve-from-hole-top'), observation('handle-pivot-to-tip')];
  if (required.some(v => !Number.isFinite(v) || v <= 0)) {
    throw new Error('Repair size, board thickness, cavity depth, valve elevation and handle reach are needed.');
  }
  const motion = p.access.handle_motion;
  if (!motion) throw new Error('The project needs sourced handle clock positions.');
  const landing = p.repair_strategy?.right_stud_landing;
  const studLanding = landing?.value ?? 0;
  if (!Number.isFinite(studLanding) || studLanding < 0 || studLanding >= width) {
    throw new Error('Right stud landing must leave clear repair width.');
  }
  const studX = width - studLanding;
  const currentTop = observation('current-hole-height') ?? height;
  const topPipe = p.observations.find(o => o.id === 'horizontal-pipe-top-gap');
  const backingDesign = p.repair_strategy?.backing_design;
  const topPipeY = backingDesign ? height-backingDesign.pipe_top_gap
    : !smallAccess && topPipe?.reference_id === 'current-hole-height'
    ? currentTop - topPipe.value : null;
  const registeredPivot = Number.isFinite(observation('valve-from-panel-top')) && Number.isFinite(observation('valve-from-panel-right'));
  const studyX = p.measurements.opening_x?.value ?? p.mockup_study?.opening_x ?? 1;
  const studyY = p.measurements.opening_y?.value ?? p.mockup_study?.opening_y ?? 14;
  return {
    revision: p.revision, sourceHash: report.source_sha256, width, height, thickness, lPair, singlePanel, smallAccess, staged, deferredSides, panelRegistered, registeredPivot,
    currentWidth: observation('current-hole-width'), cavity: observation('cavity-depth'),
    studLanding, studLandingStatus: landing?.status, studX,
    currentLeft: panelRegistered ? 0 : studX - observation('current-hole-width'),
    coverFlushRight: p.repair_strategy?.cover_right_edge === 'repair_boundary',
    cutting: p.repair_strategy?.access_cutting,
    currentTop, topPipeY, backingDesign, stiffenerDesign: p.repair_strategy?.panel_stiffeners,
    topHeaderPlanned: (p.bom ?? []).some(row => row.id === 'top-header-backer' && row.required > 0),
    studyHeight: p.measurements.opening_height?.value ?? p.mockup_study?.opening_height ?? 8,
    studyWidth: p.measurements.opening_width?.value ?? 7, studyX,
    studyY: p.measurements.opening_y?.value ?? p.mockup_study?.opening_y ?? Math.max(0, currentTop - observation('valve-from-hole-top') - 5),
    studyOverlap: p.measurements.cover_overlap?.value ?? p.mockup_study?.cover_overlap ?? 1,
    pivotY: registeredPivot ? height-observation('valve-from-panel-top') : smallAccess ? studyY+((p.measurements.opening_height?.value ?? 8)+observation('handle-pivot-to-tip'))/2
      : currentTop - observation('valve-from-hole-top'), radius: observation('handle-pivot-to-tip'),
    pivotX: registeredPivot ? width-observation('valve-from-panel-right') : smallAccess ? studyX+((p.measurements.opening_width?.value ?? 8)+observation('handle-pivot-to-tip'))/2 : studX-observation('pipe-center-from-right-stud'),
    studOffset: observation('pipe-center-from-right-stud'),
    sinkGap: observation('sink-edge-gap'),
    pipeNear: observation('stud-front-to-right-pipe') - thickness,
    openClock: motion.open_clock, closedClock: motion.closed_clock,
    clockwise: motion.rotation === 'clockwise',
  };
}

export function initialScenario(site) {
  return {
    candidate: site.smallAccess || site.staged, beforeCut: false, angle: 0, sweep: true, context: true, cover: false, pull: 0,
    boards: true, infill: false, pipeRadius: 2, notes: true,
    stiffeners: !!site.stiffenerDesign, stiffenerSetback: site.stiffenerDesign?.setback ?? 1,
    opening: { x: site.deferredSides ? 0 : site.studyX, y: site.studyY, width: site.deferredSides ? site.studX : Math.min(site.studyWidth, site.studX - site.studyX), height: site.studyHeight, overlap: site.studyOverlap },
    // Only the pipe center offset is measured. Equating it to stem-pivot x is an explicit working assumption.
    pivotX: site.pivotX,
    pivotZ: -site.thickness,
  };
}

/** Proposed pipe/backer study; gaps and sections are modeling assumptions, not a fastening detail. */
export function cavityAssembly(site, pivotX) {
  const d = site.backingDesign;
  if (!d) return null;
  const top = site.topPipeY, r = d.pipe_radius;
  const centerY = top-r, bottomY = top-2*r;
  const stacked = d.layout === 'stacked_field_fit';
  const headerBottom = stacked ? site.height-d.header_panel_overlap : top+d.header_pipe_gap;
  const leftHeight = stacked ? d.left_length : bottomY-d.left_pipe_gap;
  const leftBottom = stacked ? headerBottom-leftHeight : 0;
  return {
    pipe: { top, centerY, bottomY, radius: r, bendRadius: d.elbow_radius,
      pivotX, leftX: -d.left_run_extension, z: d.pipe_center_z },
    left: { x: -d.backer_width/2, y: leftBottom, width: d.backer_width, height: leftHeight,
      depth: d.backer_thickness, z: -site.thickness-d.backer_thickness/2 },
    header: { x: 0, y: headerBottom, width: stacked ? d.header_length : site.studX, height: d.header_height,
      depth: d.backer_thickness, z: -site.thickness-d.backer_thickness/2 },
    panelTopOverlap: site.height-headerBottom,
  };
}

/** Ribs belong to the individual drywall panels, with a vertical-only future cutting buffer. */
export function panelStiffeners(site, opening, setback) {
  const d = site.stiffenerDesign, b = site.backingDesign;
  if (!d || !b) return { valid: false, pieces: [], reason: 'No panel-stiffener study recorded.' };
  if (![opening.y, opening.height, setback].every(Number.isFinite) || setback <= 0) {
    return { valid: false, pieces: [], reason: 'Use a positive stiffener setback.' };
  }
  const x = b.backer_width/2+d.perimeter_gap;
  const width = site.studX-d.perimeter_gap-x;
  const lowerY = opening.y-setback-d.strip_width, upperY = opening.y+opening.height+setback;
  const headerBottom = site.topPipeY+b.header_pipe_gap;
  const clearance = (-site.thickness-d.thickness)-(b.pipe_center_z+b.pipe_radius);
  if (width <= 0 || lowerY < 0 || upperY+d.strip_width > Math.min(site.height, headerBottom)) {
    return { valid: false, pieces: [], reason: 'Stiffeners do not fit between perimeter supports and opening buffers.' };
  }
  if (clearance <= 0) return { valid: false, pieces: [], reason: 'Stiffener depth touches or overlaps the modeled riser.' };
  return { valid: true, verticalBuffer: setback, modeledRiserClearance: clearance,
    pieces: [{ id: 'lower-panel-stiffener', panel: site.singlePanel ? 'repair-panel' : 'repair-bottom', y: lowerY },
      { id: 'upper-panel-stiffener', panel: site.singlePanel ? 'repair-panel' : 'repair-top', y: upperY }].map(p => ({ ...p,
      x, width, height: d.strip_width, depth: d.thickness, z: -site.thickness-d.thickness/2 })) };
}

export function tipAt(site, scenario, fraction) {
  const direction = site.clockwise ? 1 : -1;
  const hours = ((site.closedClock - site.openClock) * direction + 12) % 12;
  const angle = Math.PI / 2 - (site.openClock + direction * hours * fraction) * Math.PI / 6;
  return {
    x: scenario.pivotX + site.radius * Math.cos(angle),
    y: site.pivotY + site.radius * Math.sin(angle), z: scenario.pivotZ,
  };
}

/** Installed profiles and gross handling blanks for the selected repair strategy. */
export function twoPanelLayout(site, opening) {
  const { width: W, height: H } = site;
  const { y, height: h } = opening;
  if (y <= 0 || y + h >= H) {
    return { valid: false, reason: 'Leave material above and below the opening for both repair boards.' };
  }
  if (site.singlePanel) {
    const { x, width: w } = opening;
    if (x <= 0 || x+w >= W) return { valid: false, reason: 'Leave material on both sides of the opening.' };
    return { valid: true, panels: [{ name: 'Single panel', blank: { width: W, height: H },
      points: [[0,0], [W,0], [W,H], [0,H]],
      holes: [[[x,y], [x,y+h], [x+w,y+h], [x+w,y]]] }],
      blankArea: W*H/144, netArea: (W*H-w*h)/144 };
  }
  if (site.lPair) {
    const { x, width: w } = opening;
    if (x <= 0 || x+w >= W) return { valid: false, reason: 'Leave material on both sides of the opening for the L legs.' };
    const panels = [
      { name: 'Lower-left L', blank: { width: W, height: y+h },
        points: [[0,0], [W,0], [W,y], [x,y], [x,y+h], [0,y+h]] },
      { name: 'Upper-right L', blank: { width: W, height: H-y },
        points: [[0,y+h], [x+w,y+h], [x+w,y], [W,y], [W,H], [0,H]] },
    ];
    return { valid: true, panels, blankArea: W*(H+h)/144, netArea: (W*H-w*h)/144 };
  }
  const panels = [
    { name: 'Lower', blank: { width: W, height: y },
      points: [[0, 0], [W, 0], [W, y], [0, y]] },
    { name: 'Upper', blank: { width: W, height: H - y - h },
      points: [[0, y + h], [W, y + h], [W, H], [0, H]] },
  ];
  return { valid: true, panels, blankArea: W * (H - h) / 144 };
}

/** The reported gap locates the nearest tangent plane, independently of assumed radius. */
export function pipeDepth(site, radius) {
  if (!Number.isFinite(radius) || radius <= 0) throw new Error('Pipe fitting radius must be positive.');
  return { near: site.pipeNear, center: site.pipeNear + radius, far: site.pipeNear + 2 * radius };
}

export function candidateStudy(site, opening) {
  const { x, y, width: w, height: h, overlap: o } = opening;
  if (![x, y, w, h, o].every(Number.isFinite) || x < 0 || y < 0 || w <= 0 || h <= 0 || o < 0) {
    return { valid: false, reason: 'Use positive opening dimensions and nonnegative offsets/overlap.' };
  }
  if (x + w > site.studX || y + h > site.height) {
    return { valid: false, reason: 'The candidate opening extends outside the repair boundary or into the right stud.' };
  }
  if (site.singlePanel && (w <= 2*site.cutting.finish_allowance_per_edge || h <= 2*site.cutting.finish_allowance_per_edge)) {
    return { valid: false, reason: 'The opening must leave a positive cut guide after the rasp allowance.' };
  }
  const assembly = twoPanelLayout(site, opening);
  if (!assembly.valid) return assembly;
  if (site.smallAccess) {
    return { valid: true, assembly, initialOpening: { x, y, width: w, height: h },
      cover: { x: x-o, y: y-o, width: w+2*o, height: h+2*o }, coverOverlap: o,
      fixedArea: assembly.netArea, laterArea: 0, coverArea: (w+2*o)*(h+2*o)/144, laterPieces: [] };
  }
  const laterPieces = site.deferredSides ? [] : [
    { name: 'Left infill', x: 0, y, width: x, height: h },
    { name: 'Right infill', x: x + w, y, width: site.width - x - w, height: h },
  ].filter(p => p.width > 0);
  const coverWidth = site.coverFlushRight ? site.width+o : site.studX+2*o;
  return {
    valid: true, assembly,
    initialOpening: { x: 0, y, width: site.studX, height: h },
    cover: { x: -o, y: y - o, width: coverWidth, height: h + 2 * o },
    coverOverlap: o,
    fixedArea: assembly.blankArea,
    laterArea: site.deferredSides ? null : (site.width - w) * h / 144,
    coverArea: coverWidth * (h + 2 * o) / 144,
    laterPieces,
  };
}

export function radialReachFits(site, scenario) {
  // Exact extrema for the idealized radial segment, not physical handle width or grip clearance.
  const o = scenario.opening;
  const points = [{ x: scenario.pivotX, y: site.pivotY }];
  const direction = site.clockwise ? 1 : -1;
  const hours = ((site.closedClock - site.openClock) * direction + 12) % 12;
  points.push(tipAt(site, scenario, 0), tipAt(site, scenario, 1));
  for (const clock of [3, 6, 9, 12]) {
    const distance = ((clock - site.openClock) * direction + 12) % 12;
    if (distance <= hours) points.push(tipAt(site, scenario, distance / hours));
  }
  return points.every(pt => pt.x > o.x + 1e-8 && pt.x < o.x + o.width - 1e-8 &&
    pt.y > o.y + 1e-8 && pt.y < o.y + o.height - 1e-8);
}
