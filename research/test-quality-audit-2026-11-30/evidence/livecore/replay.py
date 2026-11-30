"""Run from the packet root: python3 evidence/public/livecore/replay.py."""

from pathlib import Path
import os
import shutil
import subprocess
import tempfile


here = Path(__file__).resolve().parent
source = here.parents[2] / 'sources/livecore'
go = os.environ.get('AUDIT_GO', '/tmp/test-audit-toolchain/go/bin/go')


def run(label, argv, expected, cwd, env):
    print(f'\n[{label}] {" ".join(argv)}', flush=True)
    completed = subprocess.run(argv, cwd=cwd, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True)
    print(completed.stdout, end='')
    print(f'exit={completed.returncode}', flush=True)
    if completed.returncode != expected:
        raise SystemExit(f'Unexpected result for {label}')


with tempfile.TemporaryDirectory(prefix='livecore-wire-') as work:
    scratch = Path(work)
    project = scratch / 'project'
    shutil.copytree(source, project)
    # Keep dependencies and all build writes private. A warm build cache is optional.
    subprocess.run(['cp', '-R', '--reflink=auto', '/tmp/test-audit-gopath', str(scratch/'gopath')], check=True)
    warm_cache = Path('/tmp/test-audit-go-cache')
    if warm_cache.is_dir():
        subprocess.run(['cp', '-R', '--reflink=auto', str(warm_cache), str(scratch/'gocache')], check=True)
    else:
        (scratch/'gocache').mkdir()
    env = dict(os.environ, GOPATH=str(scratch/'gopath'), GOCACHE=str(scratch/'gocache'),
               GOMODCACHE=str(scratch/'gopath/pkg/mod'), GOPROXY='off', GOSUMDB='off',
               GOTOOLCHAIN='local', GOFLAGS='-mod=readonly', GOMAXPROCS='2', GOTELEMETRY='off')
    full = [go, 'test', '-count=1', '-v', './...']
    owner = [go, 'test', '-count=1', '-v', '-run', '^TestAuditNoteRecords$', './internal/elfcore']
    run('version', [go,'version'], 0, project, env)
    run('unchanged repository gate', full, 0, project, env)

    note_source = project/'internal/elfcore/notes.go'
    pinned = note_source.read_text()
    old = 'PutUint32(header[8:12], uint32(noteType))'
    assert pinned.count(old) == 1
    wrong = pinned.replace(old, 'PutUint32(header[8:12], uint32(NT_AUXV))')
    note_source.write_text(wrong)
    run('note type fault through unchanged gate', full, 0, project, env)
    note_source.write_text(pinned)

    shutil.copy2(here/'note_probe_test.go', project/'internal/elfcore/note_probe_test.go')
    artifact = scratch/'pinned.core'
    run('independent file reader against pinned writer', owner, 1, project, dict(env,AUDIT_CORE_COPY=str(artifact)))
    run('manual readelf display on pinned writer artifact', ['readelf','-n',str(artifact)], 0, project, env)

    assert pinned.count('uint32(nameSize)') == pinned.count('uint32(dataSize)') == 1
    corrected = pinned.replace('uint32(nameSize)', 'uint32(len(name)+1)').replace('uint32(dataSize)', 'uint32(len(data))')
    note_source.write_text(corrected)
    run('correct only declared lengths', owner, 0, project, env)
    note_source.write_text(corrected.replace(old, 'PutUint32(header[8:12], uint32(NT_AUXV))'))
    run('same type fault through independent reader', owner, 1, project, env)

    assert corrected.count('return (n + 3) &^ 3') == 1
    note_source.write_text(corrected.replace('return (n + 3) &^ 3', 'return ((n + 3) / 4) * 4'))
    run('equivalent physical padding calculation', owner, 0, project, env)
