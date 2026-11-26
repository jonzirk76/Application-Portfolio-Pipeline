import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { cpSync, existsSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { tmpdir } from 'node:os';

const root = fileURLToPath(new URL('../../', import.meta.url));
const result = spawnSync('python3', ['-m', 'workbench', 'report', '--out', 'web/public/data'], {
  cwd: root, stdio: 'inherit',
});
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
if (process.exitCode === 0) {
  const runtime = process.env.WORKBENCH_DRAWING_PYTHON || resolve(root, '../fluidstack-change-auditor/.venv/bin/python');
  const zip = resolve(root, 'web/public/data/cut-package.zip');
  const metadata = resolve(root, 'web/public/data/cut-package.json');
  // A failed generation must never leave an older drawing package advertised.
  rmSync(zip, { force: true });
  rmSync(metadata, { force: true });
  for (const name of ['review.json', 'review.md', 'artifacts']) rmSync(resolve(root, 'web/public/data', name), { recursive: true, force: true });
  if (existsSync(runtime)) {
    const drawing = spawnSync(runtime, ['-m', 'workbench', 'package-cuts', '--out', zip], { cwd: root, stdio: 'inherit' });
    if (drawing.error) throw drawing.error;
    process.exitCode = drawing.status ?? 1;
    if (process.exitCode === 0) {
      const review = spawnSync(runtime, ['-m', 'workbench', 'review-package', zip, '--out', 'web/public/data', '--with-evidence'], { cwd: root, stdio: 'inherit' });
      if (review.error) throw review.error;
      // Findings are valid review output to display; only input/runtime errors fail preparation.
      process.exitCode = [0, 1].includes(review.status) ? 0 : (review.status ?? 1);
    }
  } else {
    writeFileSync(metadata, JSON.stringify({ status: 'unavailable', reason: 'Drawing runtime unavailable. See the viewer README for package-cuts setup.' }));
  }
}

if (process.argv.includes('--review-demo') && process.exitCode === 0) {
  const runtime = process.env.WORKBENCH_DRAWING_PYTHON || resolve(root, '../fluidstack-change-auditor/.venv/bin/python');
  const destination = resolve(root, 'web/public/data/review-demo');
  const staging = mkdtempSync(join(tmpdir(), 'workbench-review-'));
  rmSync(destination, { recursive: true, force: true });
  try {
    const generated = spawnSync(runtime, ['-m', 'workbench', '--project', 'tests/fixtures/review/residential-r49.json', 'review-demo', '--out', join(staging, 'demo')], { cwd: root, stdio: 'inherit' });
    if (generated.error) throw generated.error;
    process.exitCode = generated.status ?? 1;
    if (process.exitCode === 0) cpSync(join(staging, 'demo'), destination, { recursive: true, filter: path => !path.split(/[\\/]/).includes('.history') });
  } finally {
    rmSync(staging, { recursive: true, force: true });
  }
}
