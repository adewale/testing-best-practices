"""Stage the verified transitive runtime sources and already-installed third-party packages."""
import json
import os
import re
import shutil
import sys
from pathlib import Path

evidence = Path(__file__).resolve().parent
root = evidence.parents[2]
sys.path.insert(0, str(root))
import source

revision = 'ceb42fa47215f5349cbe96ed56ef48a7b90095b4'
repo = source.repos()['trident']
assert repo['revision'] == revision
blobs = source.tree(repo)
work = Path(sys.argv[1]).resolve()
work.mkdir(parents=True, exist_ok=True)
entries = ['tests/davebench-reporting.test.ts', 'tests/three-benchmark-report.test.ts', 'tests/overall-score.test.ts', 'results/release/report.json', 'package.json', 'commands.ts', 'tests/ci-skip.json']
seen = set()
while entries:
    name = entries.pop()
    if name in seen:
        continue
    seen.add(name)
    original = source.get(repo, blobs, name)
    dest = work / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(original, dest)
    if dest.suffix not in {'.ts', '.mjs', '.js'}:
        continue
    for spec in re.findall(r"^(?:import|export)\s+(?!type\b)(?:[^\n]*?\sfrom\s*)?['\"](\.[^'\"]+)['\"]", dest.read_text(), re.M):
        child = os.path.normpath(os.path.join(os.path.dirname(name), spec))
        if child in blobs:
            entries.append(child)

# Pinned dependencies required by the imported reporters; no renderer, browser or SDK runs.
installed = Path('/workspace/mermaid-structural-repair-2026-11-29/repo/bench-report/.trident/f080278e31e4202ca89d524e4ee9e4cf3cbff038/node_modules')
for dependency in ('entities','saxes','xmlchars','yaml'):
    dest = work / 'node_modules' / dependency
    if not dest.exists():
        shutil.copytree(installed / dependency, dest)
    print(dependency, json.loads((dest / 'package.json').read_text())['version'])
(work / 'bunfig.toml').write_text('[install]\nauto = "disable"\n')
shutil.copyfile(evidence / 'family-witness.ts', work / 'family-witness.ts')
print(f'Staged {len(seen)} verified project files at {revision}')
