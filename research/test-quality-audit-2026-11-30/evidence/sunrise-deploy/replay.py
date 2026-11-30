"""Run isolated native Vitest selections and the independent Runs-route witness."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'sources' / 'sunrise-deploy'
DEPS = Path('/tmp/sunrise-deploy-assess-ji4sx_xv/node_modules')
TEST_FILES = ['test/app.test.ts', 'test/contract.test.ts']
TEST_FILTER = 'shows richer runs operations|returns stable runs props'
OMIT_PACKAGES = {
    '.vite', '.vite-temp', '.cache', '@cloudflare', '@img', 'miniflare',
    'playwright', 'playwright-core', 'typescript', 'workerd', 'wrangler',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(work, label, args, wanted, env, expected_text=None):
    command = ['npm', 'test', '--', *args]
    observation = work / 'queue-display-observation.json'
    observation.unlink(missing_ok=True)
    print(f'\n[{label}] {command!r}', flush=True)
    proc = subprocess.run(command, cwd=work, env=env, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=45)
    print(proc.stdout, end='')
    if args == ['test/runs-queue.test.ts']:
        print('Route observation:', observation.read_text())
    print(f'[{label}] exit={proc.returncode}', flush=True)
    if proc.returncode != wanted or (expected_text and expected_text not in proc.stdout):
        raise SystemExit(f'Unexpected outcome during {label}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, default=DEPS)
    args = parser.parse_args()
    deps = args.dependencies.resolve()
    assert digest(deps.parent / 'package-lock.json') == digest(SOURCE / 'package-lock.json')
    print('pinned/cached package-lock.json sha256:', digest(SOURCE / 'package-lock.json'))
    print('node:', subprocess.check_output(['node', '--version'], text=True).strip())
    print('cached vitest:', json.loads((deps / 'vitest/package.json').read_text())['version'])
    with tempfile.TemporaryDirectory(prefix='sunrise-deploy-queue-audit-') as temp:
        work = Path(temp)
        for dirname in ('app/pages', 'src'):
            shutil.copytree(SOURCE / dirname, work / dirname)
        for filename in ('package.json', 'tsconfig.json', 'vitest.config.ts', 'wrangler.jsonc',
                         'test/memory-db.ts', *TEST_FILES):
            dest = work / filename
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(SOURCE / filename, dest)
        shutil.copy2(HERE / 'runs-queue.test.ts', work / 'test/runs-queue.test.ts')
        # Copy the cached runner and its dependencies. Exclude tools used only
        # for deployment, browser capture or type checking from this trial.
        shutil.copytree(deps, work / 'node_modules', symlinks=True,
                        ignore=lambda folder, names: OMIT_PACKAGES if Path(folder) == deps else ())
        env = {**os.environ, 'NO_COLOR': '1', 'CI': '1', 'npm_config_offline': 'true',
               'npm_config_cache': str(work / '.npm-cache')}
        production = work / 'src/app.ts'
        clean = production.read_text()
        native = [*TEST_FILES, '-t', TEST_FILTER]
        witness = ['test/runs-queue.test.ts']
        run(work, 'native baseline: two existing runs tests', native, 0, env, '2 passed')
        run(work, 'pinned route versus configured queue', witness, 1, env, 'sunrise-deploy-github-dlq')

        # Ordinary fault in a distinct existing contract: the D1 fallback
        # mislabels its data source even though there are no broker credentials.
        correct_source = "if (!accountId || !token) return { ...fallback, source: 'd1' };"
        wrong_source = correct_source.replace("'d1'", "'cloudflare'")
        assert clean.count(correct_source) == 1
        production.write_text(clean.replace(correct_source, wrong_source))
        run(work, 'source-label fault: native runs tests', native, 1, env, 'cloudflare')

        # Isolate the name repair. Project the configured DLQ into the existing
        # runtime variable and use it when assembling props before any broker call.
        old_label = "processed, dlq: 'sunrise-github-dlq', maxBatchSize"
        new_label = "processed, dlq: env.GITHUB_QUEUE_DLQ_NAME || 'sunrise-github-dlq', maxBatchSize"
        assert clean.count(old_label) == 1
        production.write_text(clean.replace(old_label, new_label))
        manifest_path = work / 'wrangler.jsonc'
        manifest = json.loads(manifest_path.read_text())
        for label, new_name in [('configured instance', None), ('permitted rename', 'sunrise-local-recovery')]:
            producer = next(q for q in manifest['queues']['producers'] if q['binding'] == 'GITHUB_QUEUE')
            consumer = next(q for q in manifest['queues']['consumers'] if q['queue'] == producer['queue'])
            if new_name:
                consumer['dead_letter_queue'] = new_name
            manifest['vars']['GITHUB_QUEUE_DLQ_NAME'] = consumer['dead_letter_queue']
            manifest_path.write_text(json.dumps(manifest))
            run(work, f'scratch correction: {label}', witness, 0, env, '1 passed')
        run(work, 'scratch correction: native runs tests', native, 0, env, '2 passed')
        assert digest(SOURCE / 'src/app.ts') == hashlib.sha256(clean.encode()).hexdigest()
    print('All expected subprocess results observed.')


if __name__ == '__main__':
    main()
