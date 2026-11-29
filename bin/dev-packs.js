#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { existsSync, realpathSync } from 'node:fs';
import { delimiter, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// Invoke npm through Node so Windows .cmd quoting never handles user paths.
function npmCli() {
  const candidates = [process.env.npm_execpath,
    join(dirname(process.execPath), 'node_modules/npm/bin/npm-cli.js')];
  for (const directory of (process.env.PATH || '').split(delimiter)) {
    for (const name of ['npm', 'npm.cmd']) {
      const executable = join(directory, name);
      if (!existsSync(executable)) continue;
      const resolved = realpathSync(executable);
      candidates.push(resolved.endsWith('npm-cli.js') ? resolved :
        join(dirname(resolved), 'node_modules/npm/bin/npm-cli.js'));
    }
  }
  return candidates.find(candidate => candidate && candidate.endsWith('npm-cli.js') && existsSync(candidate));
}

function main() {
  const [major, minor] = process.versions.node.split('.').map(Number);
  if (major < 22 || (major === 22 && minor < 20)) {
    console.error('ERROR: dev-packs needs Node.js 22.20+ with npm.');
    return 1;
  }
  const candidates = process.env.DEV_PACKS_PYTHON ? [[process.env.DEV_PACKS_PYTHON]] :
    (process.platform === 'win32' ? [['py', '-3'], ['python'], ['python3']] : [['python3'], ['python']]);
  const python = candidates.find(([command, ...args]) => spawnSync(command,
    [...args, '-c', 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'],
    { stdio: 'ignore', windowsHide: true }).status === 0);
  if (!python) {
    console.error('ERROR: dev-packs needs Python 3.11+. Install it or set DEV_PACKS_PYTHON to its executable.');
    return 1;
  }
  const root = dirname(dirname(fileURLToPath(import.meta.url)));
  const result = spawnSync(python[0], [...python.slice(1), '-B', join(root, 'tools/dev_packs.py'), ...process.argv.slice(2)], {
    stdio: 'inherit', windowsHide: true,
    env: { ...process.env, DEV_PACKS_NODE: process.execPath, DEV_PACKS_NPM_CLI: npmCli() || '', PYTHONUTF8: '1' },
  });
  if (result.error) console.error(`ERROR: ${result.error.message}`);
  return result.status ?? 1;
}

try { process.exitCode = main(); }
catch (error) { console.error(`ERROR: ${error.message}`); process.exitCode = 1; }
