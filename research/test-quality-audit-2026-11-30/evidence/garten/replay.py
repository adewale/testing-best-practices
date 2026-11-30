"""Run the sampled repository tests and two scratch controls using existing Garten dependencies."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'sources/garten'
CACHED = Path(os.environ.get('GARTEN_CACHED_PROJECT', '/tmp/garten-audit-3z7byipm/repo'))
RESULTS = Path(tempfile.mkdtemp(prefix='garten-listener-receipts-'))
TESTS = ['src/EventEmitter.test.ts', 'src/Garden.test.ts']
TREE = json.loads((ROOT / 'trees/garten.json').read_text())
assert TREE['sha'] == '1bc6720bf249c94957c3c3afd1f787b163dd601d'
assert not TREE['truncated']


def verified_file(path):
    source = SOURCE / path
    data = source.read_bytes()
    actual = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
    assert actual == entries[path]['sha'], path
    return source


def run(label, *args):
    cmd = ['npm', 'run', 'test:run', '--', '--no-color', '--maxWorkers=1', *args]
    env = dict(os.environ, npm_config_offline='true', npm_config_update_notifier='false')
    process = subprocess.run(cmd, cwd=project, env=env, text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, timeout=90)
    output = f"$ {shlex.join(cmd)}\nexit {process.returncode}\n{process.stdout}"
    (RESULTS / f'{label}.txt').write_text(output)
    print(label, 'exit', process.returncode)
    for line in process.stdout.splitlines():
        if 'Test Files' in line or 'Tests  ' in line:
            print(line.strip())
    return process.returncode


def replace_in_emitter(old, new):
    assert original.count(old) == 2, old
    production.write_text(original.replace(old, new))


entries = {e['path']: e for e in TREE['tree'] if e['type'] == 'blob'}
print('Replay receipts:', RESULTS)
with tempfile.TemporaryDirectory(prefix='garten-listener-review-') as tmp:
    project = Path(tmp)
    inputs = ['package.json', 'package-lock.json', 'vitest.config.ts', 'tsconfig.json', *TESTS]
    inputs += [p for p in entries if p.startswith('src/') and p.endswith('.ts') and not p.endswith('.test.ts')]
    for path in inputs:
        dest = project / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(verified_file(path), dest)
    assert (CACHED / 'package-lock.json').read_bytes() == (project / 'package-lock.json').read_bytes()
    shutil.copytree(CACHED / 'node_modules', project / 'node_modules', symlinks=True,
                    ignore=shutil.ignore_patterns('.vite', '.vite-temp', '.cache'))
    production = project / 'src/EventEmitter.ts'
    original = production.read_text()
    observed = [run('native-baseline', *TESTS)]

    replace_in_emitter('of [...listeners]', 'of Array.from(listeners)')
    observed.append(run('allowed-snapshot', *TESTS))
    replace_in_emitter('of [...listeners]', 'of listeners')
    observed.append(run('fault-live-iteration', TESTS[0], '-t', 'a listener added during an emit'))
    production.write_text(original)

    for name, fixture in zip(TESTS, ['emitter-cases.ts', 'controller-case.ts']):
        with (project / name).open('a') as output:
            output.write('\n' + (HERE / fixture).read_text())
    observed.append(run('allowed-other-event', TESTS[0], '-t', 'another event is cleared'))
    observed.append(run('pinned-delivery', *TESTS, '-t', 'skips removed listeners after clearing|audit: destroy in a pause'))

    # Use current registry ownership for the next delivery in both public emitters.
    replace_in_emitter('if (!listeners.has(listener)) continue;',
                       'if (this.listeners.get(event) !== listeners || !listeners.has(listener)) continue;')
    observed.append(run('ownership-control', *TESTS))
    assert observed == [0, 0, 1, 0, 1, 0], observed
