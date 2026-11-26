/** Saved-report presentation only. This module has no access to candidate state. */
const $ = id => document.getElementById(id);
const length = value => value == null ? 'TBD' : `${Number(value.toFixed(4))}″`;
const quantity = value => value == null ? 'TBD' : Number(value.toFixed(4)).toString();
const dimensions = (width, height) => `${length(width)} × ${length(height)}`;
const statusLabel = { unknown: 'TBD', proposed: 'Proposed', measured: 'Measured', invalid: 'Review layout', not_required: 'Not required' };

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}
function table(container, headers, rows) {
  const node = element('table');
  const head = element('thead'), heading = element('tr');
  headers.forEach(label => { const th = element('th', label); th.scope = 'col'; heading.append(th); });
  head.append(heading);
  const body = element('tbody');
  for (const row of rows) body.append(row);
  node.append(head, body);
  container.replaceChildren(node);
}
function cutsTable(id, rows, material) {
  const rendered = rows.map(row => {
    const tr = element('tr');
    tr.dataset.part = row.id;
    const name = element('td', row.title);
    const size = element('td', dimensions(row.width, row.height), 'cut-size');
    const notes = element('td');
    if (row.shape === 'L') {
      notes.append(element('div', 'L-shaped panel · dimensions are rectangular blank bounds'));
      if (row.notch) notes.append(element('div', `Drywall notch: ${dimensions(row.notch.width, row.notch.height)} · ${row.notch.corner.replaceAll('_', ' ')}`));
    }
    if (row.opening) {
      notes.append(element('div', `Finished opening: ${dimensions(row.opening.width, row.opening.height)} · ${row.opening.action === 'cut_template' ? 'cut cardboard' : 'mark only before attachment'}`));
      notes.append(element('div', `Left ${length(row.opening.x-(row.margins?.left ?? 0))} / bottom ${length(row.opening.y-(row.margins?.bottom ?? 0))} from drywall edges`));
      if (row.cut_guide) notes.append(element('div', `Cut after attachment: ${dimensions(row.cut_guide.width, row.cut_guide.height)} · rasp ${length(row.cut_guide.allowance_per_edge)} per edge`));
    }
    if (row.notes) notes.append(element('small', row.notes));
    if (material === 'cardboard') {
      notes.append(element('div', `${row.represents === 'wood' ? 'Wood face' : 'Drywall outline'}: ${dimensions(row.nominal_width, row.nominal_height)}`));
      if (row.represents === 'wood') {
        notes.append(element('small', `Wood thickness to check separately: ${length(row.reference_thickness)}`));
      }
      if (!Object.values(row.margins).some(Boolean)) {
        notes.append(element('small', 'True-size face · no added tape margin'));
      } else if (row.id !== 'temporary-cover') {
        notes.append(element('small', `Tape margins L ${length(row.margins.left)} / R ${length(row.margins.right)} / T ${length(row.margins.top)} / B ${length(row.margins.bottom)}`));
      } else notes.append(element('small', 'Design cover size; no extra tape margin'));
      if (row.study_inputs?.length) notes.append(element('small', 'Uses saved provisional study dimensions'));
    } else if (row.missing?.length) {
      notes.append(element('small', `Awaiting: ${row.missing.map(key => key.replaceAll('_', ' ')).join(', ')}`));
    } else notes.append(element('small', material === 'later' ? 'Later phase · suitable offcuts if available' : `${material === 'backing' ? 'Wood' : 'Board'} thickness: ${length(row.thickness)}`));
    tr.append(name, element('td', String(row.quantity)), size, notes, element('td', statusLabel[row.status] ?? row.status));
    return tr;
  });
  table($(id), ['Part', 'Qty', 'Cut blank · W × H', material === 'cardboard' ? 'Outline to mark / margins' : 'Design notes', 'Dimensions'], rendered);
}
function bomTable(id, rows) {
  const rendered = rows.map(row => {
    const tr = element('tr');
    tr.dataset.material = row.id;
    const title = element('td');
    title.append(element('div', row.title));
    const detail = element('details');
    detail.append(element('summary', 'Specification & notes'), element('p', row.specification || 'Specification TBD'), element('p', row.notes || ''));
    title.append(detail);
    if (row.inventory_review) title.append(element('p', row.inventory_review));
    tr.append(title, ...[row.unit, row.required, row.on_hand, row.ordered, row.consumed, row.to_buy].map((value, i) => element('td', i === 0 ? value : quantity(value))));
    return tr;
  });
  table($(id), ['Material', 'Unit', 'Required', 'Available', 'Ordered', 'Used', 'To buy'], rendered);
}

export function setupCutView(report, dataBase = './data/') {
  const tabs = [...document.querySelectorAll('.page-tabs [role="tab"]')];
  function select(tab, focus = false) {
    for (const button of tabs) {
      const active = button === tab;
      button.setAttribute('aria-selected', String(active));
      button.tabIndex = active ? 0 : -1;
      $(button.getAttribute('aria-controls')).hidden = !active;
    }
    if (focus) tab.focus();
  }
  tabs.forEach((tab, i) => {
    tab.addEventListener('click', () => select(tab));
    tab.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      const index = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (i + (event.key === 'ArrowLeft' ? -1 : 1) + tabs.length) % tabs.length;
      select(tabs[index], true);
    });
  });
  $('print-cuts').addEventListener('click', () => window.print());
  const cuts = report.cut_lists;
  if (!cuts) throw new Error('Saved cut lists are missing. Refresh the project report.');
  $('cut-source').textContent = `Canonical revision ${cuts.revision} · ${cuts.source_sha256.slice(0, 10)} · dimensions in inches`;
  if (report.project.site_conditions?.some(c => c.id === 'post-cutback-survey' && c.status !== 'superseded')) {
    $('cut-source').textContent += ' · New opening measurements await rasping; retained sizes are earlier planning dimensions.';
  }
  if (report.project.repair_strategy?.layout && ['two_l_panels', 'single_panel'].includes(report.project.repair_strategy.layout)) {
    const m = report.project.measurements;
    $('cut-source').textContent += ` · ${dimensions(m.patch_width.value, m.patch_height.value)} coverage / ${dimensions(m.opening_width.value, m.opening_height.value)} access target. Placement requires a field trial; final cover TBD.`;
  }
  if (report.project.repair_strategy?.defer_side_infill_dimensions) $('cut-source').textContent += ' · Two rectangular boards around an 8-inch-high full-width band. Side infill waits for permanent access design; actual cover overlap TBD.';
  if (report.project.issues.some(issue => issue.id === 'coverage-height-recheck' && issue.status === 'open')) $('cut-source').textContent += ' · HOLD FINAL BOARD CUTS: recheck actual hole versus full-coverage height and the footer/bottom datum. Backing rows describe reported cut members.';
  cutsTable('drywall-cuts', cuts.drywall, 'drywall');
  cutsTable('cardboard-cuts', cuts.cardboard, 'cardboard');
  cutsTable('backing-cuts', cuts.backing ?? [], 'backing');
  $('backing-section').hidden = !(cuts.backing?.length);
  cutsTable('later-cuts', cuts.later, 'later');
  cutsTable('stiffener-cuts', cuts.stiffeners ?? [], 'stiffeners');
  $('stiffener-section').hidden = !(cuts.stiffeners?.length);
  bomTable('bom-now', report.bom.filter(row => row.phase === 'now'));
  bomTable('bom-later', report.bom.filter(row => row.phase === 'later'));
  fetch(`${dataBase}cut-package.json`, { cache: 'no-store' }).then(response => {
    if (!response.ok) throw new Error('Drawing package unavailable.');
    return response.json();
  }).then(metadata => {
    if (metadata.source_sha256 !== report.source_sha256 || metadata.revision !== report.revision) {
      throw new Error('Drawing package is awaiting an update for this revision.');
    }
    $('package-download').href = `${dataBase}cut-package.zip?v=${metadata.archive_sha256}`;
    $('package-download').hidden = false;
    const cardboard = metadata.drawings.filter(row => row.stage === 'cardboard').length;
    const drywall = metadata.drawings.filter(row => row.stage === 'drywall').length;
    const stiffeners = metadata.drawings.filter(row => row.stage === 'stiffeners').length;
    const backing = metadata.drawings.filter(row => row.stage === 'backing').length;
    $('package-status').textContent = `Package r${metadata.revision}: ${cardboard} cardboard, ${drywall} drywall${backing ? `, ${backing} proposed wood backing` : ''}${stiffeners ? ` and ${stiffeners} provisional stiffener` : ''} drawings, DXF + SVG, cut list, BOM, source and hash manifest. Unresolved parts are listed in the package manifest.`;
  }).catch(error => { $('package-status').textContent = error.message; });
}
