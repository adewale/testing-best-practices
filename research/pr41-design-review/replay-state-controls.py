"""Record the grade and per-implementation pytest result of every state audit control."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2] / "skill-development/evals"
sys.path.insert(0, str(ROOT))
from behavioral_oracle import run_tests, trusted_sample


def check(fixture, candidate):
    assert trusted_sample(candidate, fixture)
    sample = candidate.name
    outcomes = {}
    for version in ("fixed", "equivalent", "buggy"):
        module, = (fixture / version).glob("*.py")
        run = run_tests(candidate, {module.name: module.read_text()}, True, 30)
        expected = int(
            (sample == "good" and version == "buggy")
            or (sample == "private-storage" and version in {"buggy", "equivalent"})
        )
        assert run.exit_code == expected, (fixture.name, sample, version, run)
        expected_status = "failure" if expected else "pass"
        assert set(run.outcomes.values()) == {expected_status}, (fixture.name, sample, version, run)
        outcomes[version] = {"pytest_exit": run.exit_code, "cases": {".".join(k): v for k, v in run.outcomes.items()}}

    command = [sys.executable, str(fixture / "oracle.py"), str(candidate)]
    graded = subprocess.run(command, text=True, capture_output=True, timeout=120)
    assert graded.returncode == (0 if sample == "good" else 1), (command, graded)
    diagnostic = (graded.stdout + graded.stderr).strip()
    marker = {
        "good": ": failed tests:",
        "starting-suite": "broken behavior survived",
        "mock-only": "broken behavior survived",
        "private-storage": "requires passing, non-skipped tests",
    }[sample]
    assert marker in diagnostic, (sample, diagnostic)
    record = {"fixture": fixture.name, "sample": sample, "implementations": outcomes,
              "oracle_command": command, "oracle_exit": graded.returncode, "oracle_detail": diagnostic}
    print(f"{fixture.name}/{sample}: expected pytest outcomes and grade verified", flush=True)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="new output file; retained evidence is never overwritten")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("use a new output file")
    assert os.environ.get("TBP_TRUSTED_FIXTURE_SELF_TEST") == "1"
    fixtures = sorted((ROOT / "fixtures").glob("e8[012]-python-state-*"))
    assert len(fixtures) == 3
    fixtures_and_candidates = []
    hashes = {}
    for fixture in fixtures:
        manifest = json.loads((fixture / "manifest.json").read_text())
        samples = [manifest["good_sample"], *manifest["bad_samples"]]
        assert len(samples) == 4 and len(set(samples)) == 4
        for sample in samples:
            fixtures_and_candidates.append((fixture, fixture / sample))
        starting_file, = (fixture / "samples/starting-suite").glob("test_*.py")
        prompt = (fixture / "prompt.md").read_text()
        assert starting_file.read_text() in prompt
        assert starting_file.name in prompt
        for path in sorted(fixture.rglob("*")):
            if path.is_file() and path.suffix in {".py", ".md", ".json"}:
                hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()

    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(check, *pair) for pair in fixtures_and_candidates]
        controls = [f.result() for f in futures]
    report = {"runtime": sys.executable, "python": sys.version, "pytest": pytest.__version__,
              "trust": "checked-in controls only", "model_trials": 0, "controls": controls,
              "file_sha256": hashes}
    with args.output.open("x") as output:
        output.write(json.dumps(report, indent=2) + "\n")
