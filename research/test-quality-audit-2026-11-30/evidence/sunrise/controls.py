"""Run one Sunrise Workers observation in an isolated copy backed by its locked dependencies."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2] / 'sources' / 'sunrise'
NATIVE = ['test/queue.test.ts', 'test/queue-roundtrip.test.ts', 'test/scanner.test.ts', 'test/enrichment.test.ts']
SCENARIOS = ['baseline', 'fault', 'allowed', 'observations', 'healthy', 'repair']


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError('Unexpected source for the trial: ' + old[:80])
    return source.replace(old, new)


def trial(scenario, source):
    if scenario == 'fault':
        return replace_once(source, 'processed_count = processed_count + 1', 'processed_count = processed_count + 2')
    if scenario == 'allowed':
        # Both batch sizes obey the provider limit, deliver all messages, and use sendBatch.
        return replace_once(source, 'i += 10) await queue.sendBatch(messages.slice(i, i + 10)',
                            'i += 1) await queue.sendBatch(messages.slice(i, i + 1)')
    if scenario == 'repair':
        # Narrow sequential control only. A guard alone cannot settle concurrent deliveries
        # or recover every partial write.
        source = replace_once(source, '  if (!row) return;', "  if (!row || row.processing_status === 'processed') return;")
        source = replace_once(source, '      await retryD1(() => env.DB.prepare(`INSERT INTO action_items',
                              '      const stored = await retryD1(() => env.DB.prepare(`INSERT INTO action_items')
        source = replace_once(source, 'source = excluded.source`)', 'source = excluded.source RETURNING id`)')
        source = replace_once(source, 'JSON.stringify(item.evidence ?? {}), item.source).run());',
                              'JSON.stringify(item.evidence ?? {}), item.source).first<{ id: string }>());')
        return replace_once(source, '.bind(crypto.randomUUID(), item.id,', '.bind(crypto.randomUUID(), stored!.id,')
    return source


def run(scenario, dependencies, project):
    if (dependencies.parent / 'package-lock.json').read_bytes() != (project / 'package-lock.json').read_bytes():
        raise ValueError('Provide the installed dependency tree for the frozen lockfile')
    with tempfile.TemporaryDirectory(prefix='sunrise-native-') as work:
        root = Path(work)
        for folder in ['src', 'app', 'migrations']:
            shutil.copytree(project / folder, root / folder)
        for rel in ['package.json', 'package-lock.json', 'vitest.config.ts', 'vite.config.ts', 'wrangler.jsonc',
                    'tsconfig.json', 'CHANGELOG.md', 'sunrise.version.json', 'test/setup.workers.ts',
                    'test/browser-globalSetup.ts', 'test/preview-port.ts', *NATIVE]:
            (root / rel).parent.mkdir(exist_ok=True)
            shutil.copyfile(project / rel, root / rel)
        subprocess.run(['cp', '-a', '--reflink=auto', dependencies, root / 'node_modules'], check=True)
        for cache in ['.vite', '.vite-temp', '.cache']:
            shutil.rmtree(root / 'node_modules' / cache, ignore_errors=True)
        owner = root / 'src/scanner.ts'
        owner.write_text(trial(scenario, owner.read_text()))
        shutil.copyfile(HERE / 'receipts.test.ts', root / 'test/receipts.test.ts')
        tests = NATIVE if scenario in ('baseline', 'fault', 'allowed') else ['test/receipts.test.ts']
        args = ['npm', 'run', 'test', '--', '--project', 'workers', *tests]
        if scenario == 'healthy':
            args += ['-t', 'two distinct deliveries|single-version review']
        env = {**os.environ, 'CI': '1', 'WRANGLER_SEND_METRICS': 'false', 'WRANGLER_LOG_PATH': str(root / 'runtime.log'),
               'XDG_CONFIG_HOME': str(root / 'config'), 'NO_COLOR': '1'}
        result = subprocess.run(args, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                timeout=90, text=True)
        print('$ ' + ' '.join(args), flush=True)
        print(re.sub(r'\x1b\[[0-9;]*[mK]', '', result.stdout))
        print('exit', result.returncode, flush=True)
        return result.returncode


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('scenario', choices=SCENARIOS)
    parser.add_argument('dependencies', type=Path)
    parser.add_argument('--source', type=Path, help='Checkout of Sunrise at 360f413b742b7e95d2b856044cca49a9bcea8e32')
    args = parser.parse_args()
    dependencies = args.dependencies.resolve()
    project = args.source or (PROJECT if PROJECT.is_dir() else dependencies.parent)
    raise SystemExit(run(args.scenario, dependencies, project.resolve()))
