/** Read-only evidence. SVG companions use image context with scripts disabled. */
const $ = id => document.getElementById(id);
const cases = { clean: 'Unchanged package', stale: 'Old package / newer project',
  csv: 'Wrong CSV dimension / valid hashes', dxf: 'Wrong DXF outline / valid hashes',
  integrity: 'Artifact hash mismatch', corrected: 'Corrected and revalidated' };

function node(tag, text) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  return el;
}
function safeArtifact(name) {
  return /^[a-zA-Z0-9_.\-/]+$/.test(name) && !name.split('/').includes('..') && !name.startsWith('/');
}

function evidence(container, finding, dataBase, project) {
  container.hidden = false;
  container.dataset.finding = finding.occurrence_id;
  const title = node('h3', `${finding.rule} · ${finding.result} · ${finding.part_id ?? finding.field}`);
  const values = node('pre', JSON.stringify({ expected: finding.expected, observed: finding.observed,
    units: 'inches for dimensions', tolerance: '0.001 in' }, null, 2));
  container.replaceChildren(title, node('p', finding.message), values);
  for (const ref of finding.evidence) {
    const p = node('p');
    const link = node('a', `${ref.artifact} · ${ref.locator}`);
    const name = ref.artifact === 'current_project' ? 'report.json' : `artifacts/${ref.artifact}`;
    if (safeArtifact(name)) {
      link.href = dataBase + name;
      link.download = '';
    }
    p.append(link, node('small', `${ref.artifact === 'current_project' ? 'Canonical project' : 'Artifact byte'} SHA-256: ${ref.sha256 ?? 'unavailable'}`));
    if (ref.row) p.append(node('pre', JSON.stringify(ref.row, null, 2)));
    if (ref.artifact === 'current_project') {
      const detail = ref.locator.startsWith('issues/') ? project.issues.find(i => i.id === ref.locator.split('/')[1])
        : ref.locator === 'access' ? project.access
          : ref.locator === 'revision' ? { revision: project.revision }
            : { patch_width: project.measurements.patch_width, patch_height: project.measurements.patch_height };
      p.append(node('pre', JSON.stringify(detail, null, 2)));
    }
    container.append(p);
  }
  if (finding.stage === 'drywall' && ['repair-top', 'repair-bottom'].includes(finding.part_id)) {
    container.append(node('p', 'SVG companion preview. The checked DXF contour and CSV row are separate evidence above.'));
    const image = node('img');
    image.alt = `${finding.part_id} companion drawing`;
    image.src = `${dataBase}artifacts/drawings/drywall-${finding.part_id}.svg`;
    container.append(image);
  }
}

export async function setupReviewView(projectReport, dataBase, onLocate) {
  const demo = new URLSearchParams(location.search).get('review') === 'demo';
  $('review-report-download').href = `${dataBase}review.json`;
  if (demo) {
    $('review-case-label').hidden = false;
    $('review-demo-link').hidden = true;
    const selected = new URLSearchParams(location.search).get('case') ?? 'csv';
    for (const [value, text] of Object.entries(cases)) {
      const option = node('option', text);
      option.value = value;
      $('review-case').append(option);
    }
    $('review-case').value = selected;
    $('review-case').addEventListener('change', event => {
      const params = new URLSearchParams({ review: 'demo', case: event.target.value, tab: 'review' });
      location.search = params.toString();
    });
    $('review-bundle-download').hidden = false;
    $('review-bundle-download').href = './data/review-demo/review-bundle.zip';
  }
  try {
    const response = await fetch(`${dataBase}review.json`, { cache: 'no-store' });
    if (!response.ok) throw new Error('Review unavailable. Generate with the drawing runtime; see README.');
    const review = await response.json();
    if (review.source_sha256 !== projectReport.source_sha256) throw new Error('Review is for a different project revision. Regenerate data.');
    $('review-source').textContent = `${demo ? 'SYNTHETIC demonstration' : 'Saved project'} · revision ${review.revision} · ${review.source_sha256.slice(0, 12)} · review ${review.id.slice(0, 12)}`;
    $('review-summary').textContent = Object.entries(review.summary).map(([key, n]) => `${n} ${key.replaceAll('_', ' ')}`).join(' · ');
    const table = node('table'), head = node('tr');
    for (const text of ['Result', 'Rule', 'Target', 'Finding', 'Evidence']) head.append(node('th', text));
    table.append(head);
    const body = node('tbody');
    const order = { fail: 0, unknown: 1, pass: 2, not_applicable: 3 };
    const sorted = [...review.findings].sort((a, b) => order[a.result] - order[b.result]);
    for (const finding of sorted) {
      const row = node('tr');
      row.dataset.rule = finding.rule;
      row.dataset.result = finding.result;
      row.dataset.part = finding.part_id ?? '';
      row.dataset.stage = finding.stage ?? '';
      const cell = node('td'), inspect = node('button', 'Inspect');
      inspect.type = 'button';
      inspect.addEventListener('click', () => {
        evidence($('review-evidence'), finding, dataBase, projectReport.project);
        $('review-evidence').scrollIntoView({ block: 'nearest' });
      });
      cell.append(inspect);
      if (finding.stage === 'drywall' && projectReport.geometry.pieces?.some(p => p.id === finding.part_id)) {
        const locate = node('button', 'Locate part');
        locate.type = 'button';
        locate.addEventListener('click', () => {
          onLocate(finding.part_id);
          let selected = $('review-model-evidence');
          if (!selected) {
            selected = node('section'); selected.id = 'review-model-evidence';
            selected.className = 'cut-section review-inline';
            document.querySelector('#panel-model .workspace').append(selected);
          }
          evidence(selected, finding, dataBase, projectReport.project);
          $('tab-model').click();
        });
        cell.append(locate);
      }
      row.append(node('td', finding.result.replaceAll('_', ' ')), node('td', finding.rule),
        node('td', finding.part_id ? `${finding.stage}/${finding.part_id}` : finding.field), node('td', finding.message), cell);
      body.append(row);
    }
    table.append(body);
    $('review-findings').replaceChildren(table);
    if (sorted.length) evidence($('review-evidence'), sorted[0], dataBase, projectReport.project);
    if (demo) {
      const response = await fetch(`${dataBase}correction.json`, { cache: 'no-store' });
      if (response.ok) $('review-correction').textContent = JSON.stringify(await response.json(), null, 2);
    }
  } catch (error) {
    $('review-source').textContent = error.message;
  }
  if (new URLSearchParams(location.search).get('tab') === 'review') $('tab-review').click();
}
