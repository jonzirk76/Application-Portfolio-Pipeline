import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { existsSync, rmSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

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
  if (existsSync(runtime)) {
    const drawing = spawnSync(runtime, ['-m', 'workbench', 'package-cuts', '--out', zip], { cwd: root, stdio: 'inherit' });
    if (drawing.error) throw drawing.error;
    process.exitCode = drawing.status ?? 1;
  } else {
    writeFileSync(metadata, JSON.stringify({ status: 'unavailable', reason: 'Drawing runtime unavailable. See the viewer README for package-cuts setup.' }));
  }
}
