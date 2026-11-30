"""Replay against private copies of the pinned source and available dependencies."""
from collections import defaultdict
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

evidence = Path(__file__).resolve().parent
bun = '/workspace/mermaid-skill-comparison-2026-11-27/toolchain/node_modules/.bin/bun'
aux_modules = Path('/tmp/maintainerbot-current-audit-c5exkb2l/source/node_modules/.pnpm')

def run(label, args, work, expected):
    print(f'\n[{label}]\n$ {shlex.join(args)}', flush=True)
    result = subprocess.run(args, cwd=work, capture_output=True, text=True, timeout=35)
    print(result.stdout + result.stderr + f'EXPERIMENT EXIT {result.returncode}', flush=True)
    if result.returncode != expected:
        raise RuntimeError(f'{label} expected exit {expected}, got {result.returncode}')
    return result.stdout + result.stderr

def edit(work, before, after):
    p = work / 'unified/three-benchmark-report.ts'
    s = p.read_text()
    assert s.count(before) == 1, before
    p.write_text(s.replace(before, after))

def release_check(work):
    report = json.loads((work / 'results/release/report.json').read_text())
    rejected = set(report['corpus']['referenceRejected'])
    groups = defaultdict(list)
    for row in report['runs']:
        cases = report['plans']['terminal' if row['format'] == 'terminal' else 'images']['cases']
        failed = set()
        for ranges in row['failures'].values():
            for span in ranges.split(','):
                a, _, b = span.partition('-')
                failed.update(cases[i] for i in range(int(a), int(b or a) + 1))
        assert len(failed) == row['failed']
        raw = len(cases) - len(failed)
        assert raw == row['completed']
        accepted = len(set(cases) - failed - rejected)
        groups[row['project'], row['format']].append((raw, accepted, row['run']))
    differences = []
    for key, runs in groups.items():
        assert len(runs) == 3
        raw_repeat = min(runs, key=lambda x: (x[0], x[2]))[2]
        accepted_repeat = min(runs, key=lambda x: (x[1], x[2]))[2]
        if raw_repeat != accepted_repeat:
            differences.append((key, raw_repeat, accepted_repeat))
    print(f"Release: {len(report['runs'])} repeats; {len(groups)} ranked lanes; {len(rejected)} rejected inputs; differing counted repeats: {differences}")
    assert len(groups) == sum(len(report['rankings'][f]) for f in ['svg','png','terminal']) and not differences

with tempfile.TemporaryDirectory(prefix='trident-family-audit-') as tmp:
    work = Path(tmp) / 'pinned'
    run('prepare', [sys.executable, str(evidence / 'prepare.py'), str(work)], evidence, 0)
    run('runtime', [bun, '--version'], work, 0)
    exact_tests = ['tests/overall-score.test.ts','tests/three-benchmark-report.test.ts']
    run('pinned-report-and-synthesis', [bun,'test','--no-install','--timeout','30000',*exact_tests], work, 0)
    release_check(work)
    for credit, order, expected in [('legacy','normal',0),('legacy','reverse',0),('accepted','normal',1),('accepted','reverse',1)]:
        out = run(f'pinned-{credit}-{order}',[bun,'--no-install','family-witness.ts',credit,order],work,expected)
        assert 'Results snapshot is current.' in out
        if expected == 1:
            assert 'AssertionError: Expected values to be strictly equal' in out and '"acceptedRepeat":2' in out

    # The family-test module alone imports js-yaml via an unrelated source reader. This available
    # version differs from the pin; the family-row tests do not call its YAML functions.
    for dep, version in [('js-yaml','5.4.1'),('argparse','2.0.1')]:
        shutil.copytree(aux_modules / f'{dep}@{version}' / 'node_modules' / dep, work / 'node_modules' / dep)
    family_tests = [bun,'test','--no-install','--timeout','30000','tests/davebench-reporting.test.ts']
    run('pinned-reporting-local-yaml-5.4.1',family_tests,work,0)
    fault = Path(tmp) / 'wrong-first-repeat'
    shutil.copytree(work, fault)
    edit(fault,'a.completed - b.completed || a.run - b.run','a.run - b.run')
    failed = run('first-repeat-fault',family_tests,fault,1)
    assert '(fail) family completion uses the run the league count comes from and its recorded failures' in failed

    repair = Path(tmp) / 'use-counted-repeat'
    shutil.copytree(work, repair)
    edit(repair, 'import { acceptedRankings }', 'import { acceptedCompletion, acceptedRankings, type DavebenchFormat }')
    edit(repair, '    const rows: string[][] = []\n    for (const ranked', "    const counted = davebench.credit?.basis === 'reference-accepted' ? new Map(acceptedCompletion(davebench, format as DavebenchFormat).rows.map(row => [row.project, row.run])) : undefined\n    const rows: string[][] = []\n    for (const ranked")
    edit(repair, '      const run = runs[0]', '      const run = counted ? runs.find((r: any) => r.run === counted.get(ranked.project)) : runs[0]')
    run('repair-native-tests',[*family_tests,*exact_tests],repair,0)
    for credit in ['accepted','legacy']:
        for order in ['normal','reverse']:
            out=run(f'repair-{credit}-{order}',[bun,'--no-install','family-witness.ts',credit,order],repair,0)
            assert 'Results snapshot is current.' in out
