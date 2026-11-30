"""Run the unchanged phase test file and an independent francium transition check."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parents[3] / "sources/atlas"
RUNNER = Path(os.environ.get("ATLAS_DEPS", "/tmp/atlas-assessment-hfe7tg/node_modules"))
GENERATORS = Path(os.environ.get("FAST_CHECK_DEPS", "/workspace/mermaid-structural-repair-2026-11-29/repo/node_modules"))
ORIGINAL = "return tempK < meltingPoint ? 'solid' : 'liquid';"
VARIANTS = {
    "baseline": ORIGINAL,
    "fault": "return tempK <= meltingPoint ? 'solid' : 'liquid';",
    "allowed": "if (tempK < meltingPoint) return 'solid';\n    return 'liquid';",
}


def run(cmd, cwd):
    print("$", " ".join(cmd), flush=True)
    env = {**os.environ, "NO_COLOR": "1", "npm_config_offline": "true", "npm_config_update_notifier": "false"}
    proc = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True)
    print(proc.stdout, end="")
    print(proc.stderr, end="")
    print("exit", proc.returncode, flush=True)
    return proc.returncode


with tempfile.TemporaryDirectory(prefix="atlas-phase-trials-") as tmp:
    trial = Path(tmp)
    deps = trial / "node_modules"
    shutil.copytree(RUNNER, deps, symlinks=True, ignore=shutil.ignore_patterns(".vite", ".vite-temp"))
    for pkg in ("fast-check", "pure-rand"):
        shutil.copytree((GENERATORS / pkg).resolve(), deps / pkg)
    for pkg in ("vitest", "fast-check", "pure-rand"):
        print(pkg, json.loads((deps / pkg / "package.json").read_text())["version"])
    for name in ("package.json", "src/lib/phase.ts", "tests/phase.test.ts", "data/generated/grid-elements.json"):
        path = trial / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, path)
    (trial / "audit.config.mjs").write_text("export default { test: { environment: 'node' } };\n")
    (trial / "threshold.mjs").write_text("""
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { phaseAtTemperature } from './src/lib/phase.ts';
const data = JSON.parse(readFileSync('./data/generated/grid-elements.json'));
const fr = data.find(el => el.symbol === 'Fr');
assert.equal(fr.meltingPoint, 300);
assert.equal(fr.boilingPoint, null);
const observed = [299, 300, 301].map(k => phaseAtTemperature(k, fr.meltingPoint, fr.boilingPoint));
console.log('Fr at 299, 300, 301 K:', observed);
assert.deepEqual(observed, ['solid', 'liquid', 'liquid']);
""")
    phase = trial / "src/lib/phase.ts"
    clean = phase.read_text()
    assert clean.count(ORIGINAL) == 1
    for name, change in VARIANTS.items():
        print("\n" + name, flush=True)
        phase.write_text(clean.replace(ORIGINAL, change))
        native = run(["npm", "run", "test", "--", "--config", "audit.config.mjs", "tests/phase.test.ts"], trial)
        direct = run(["node", "threshold.mjs"], trial)
        assert native == 0 and direct == (1 if name == "fault" else 0)
