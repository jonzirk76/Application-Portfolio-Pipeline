/** All lengths are inches. Scenario values never write back to the field record. */
export function siteFromReport(report) {
  const p = report.project;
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
  return {
    revision: p.revision, sourceHash: report.source_sha256, width, height, thickness,
    currentWidth: observation('current-hole-width'), cavity: observation('cavity-depth'),
    pivotY: height - observation('valve-from-hole-top'), radius: observation('handle-pivot-to-tip'),
    studOffset: observation('pipe-center-from-right-stud'),
    sinkGap: observation('sink-edge-gap'),
    pipeNear: observation('stud-front-to-right-pipe') - thickness,
    openClock: motion.open_clock, closedClock: motion.closed_clock,
    clockwise: motion.rotation === 'clockwise',
  };
}

export function initialScenario(site) {
  return {
    candidate: false, angle: 0, sweep: true, context: true, cover: false, pull: 0,
    boards: true, infill: false, pipeRadius: 2,
    opening: { x: 1, y: Math.max(0, site.pivotY - 5), width: Math.min(7, site.width - 1), height: 8, overlap: 1 },
    // Only the pipe center offset is measured. Equating it to stem-pivot x is an explicit working assumption.
    pivotX: site.width - site.studOffset,
    pivotZ: -site.thickness,
  };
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

/** Initial boards are plain rectangles above/below the full-width access band. */
export function twoPanelLayout(site, opening) {
  const { width: W, height: H } = site;
  const { y, height: h } = opening;
  if (y <= 0 || y + h >= H) {
    return { valid: false, reason: 'Leave material above and below the opening for both repair boards.' };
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
  if (x + w > site.width || y + h > site.height) {
    return { valid: false, reason: 'The candidate opening extends outside the repair boundary.' };
  }
  const assembly = twoPanelLayout(site, opening);
  if (!assembly.valid) return assembly;
  const laterPieces = [
    { name: 'Left infill', x: 0, y, width: x, height: h },
    { name: 'Right infill', x: x + w, y, width: site.width - x - w, height: h },
  ].filter(p => p.width > 0);
  return {
    valid: true, assembly,
    initialOpening: { x: 0, y, width: site.width, height: h },
    cover: { x: -o, y: y - o, width: site.width + 2 * o, height: h + 2 * o },
    coverOverlap: o,
    fixedArea: assembly.blankArea,
    laterArea: (site.width - w) * h / 144,
    coverArea: (site.width + 2 * o) * (h + 2 * o) / 144,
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
