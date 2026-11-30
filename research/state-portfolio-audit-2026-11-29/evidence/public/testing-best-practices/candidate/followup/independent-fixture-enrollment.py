"""Exercise manifest transitions on four real fixtures and the unchanged public self-test runner."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


source = Path(sys.argv[1]).resolve() / "skill-development"
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
rows = []
all_manifests = list((source / "evals/fixtures").glob("*/manifest.json"))


def sample_paths(manifest, kind):
    plural, single = f"{kind}_samples", f"{kind}_sample"
    return manifest[plural] if plural in manifest else [manifest[single]]


for path in all_manifests:
    manifest = json.loads(path.read_text())
    assert sample_paths(manifest, "good") and sample_paths(manifest, "bad")

with tempfile.TemporaryDirectory() as directory:
    scratch = Path(directory)
    (scratch / "scripts").mkdir()
    for name in ["run-fixture-oracles.py", "prompt_eval_outcomes.py", "prompt_eval_registry.py"]:
        shutil.copyfile(source / "scripts" / name, scratch / "scripts" / name)
    for fixture in ["e20-go-zero-value", "e26-rust-result-proptest", "e27-typescript-playwright-flake",
                    "e57-python-damp-shared-fixture"]:
        target = scratch / "evals/fixtures" / fixture
        shutil.copytree(source / "evals/fixtures" / fixture, target)
    path = target / "manifest.json"
    original = json.loads(path.read_text())
    for label, changes in [
        ("unmodified four-fixture control", {}),
        ("known-good sample enrolled as negative", {"bad_samples": ["samples/good"]}),
        ("empty negative list", {"bad_samples": []}),
        ("both lists empty", {"bad_samples": [], "good_samples": []}),
    ]:
        path.write_text(json.dumps({**original, **changes}))
        cmd = [sys.executable, "scripts/run-fixture-oracles.py"]
        p = subprocess.run(cmd, cwd=scratch, env=env, text=True, capture_output=True)
        rows.append({"case": label, "exit": p.returncode, "stdout": p.stdout.splitlines(),
                     "stderr": p.stderr.splitlines()})
    assert [r["exit"] for r in rows] == [0, 1, 1, 1]
    assert any("bad controls require a nonempty sample list" in s for s in rows[2]["stderr"])
    assert any("good controls require a nonempty sample list" in s for s in rows[3]["stderr"])

print(json.dumps({"shipped_manifests_with_both_sample_kinds": len(all_manifests), "runs": rows}, indent=2))
