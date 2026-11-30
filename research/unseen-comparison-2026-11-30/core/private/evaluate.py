"""Evaluate candidate tests in bounded Docker; native controls use curator code only."""

import argparse
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

sys.dont_write_bytecode = True
from implementations import MODULES, implementations


PRIVATE = Path(__file__).resolve().parent
CASES = PRIVATE.parent / "cases"
IMAGE = "sha256:3ce7d4be93a02b844b24c1e96461ce8e38b24156d86554f18a53e65c0166caf6"
CACHES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}


def suite_files(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Missing regular tests directory")
    data = {}
    size = 0
    for path in sorted(directory.rglob("*")):
        relative = path.relative_to(directory)
        if any(part in CACHES for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError(f"Symlink is not a test artifact: {relative}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"Unexpected test artifact type: {relative}")
        size += path.stat().st_size
        if size > 1024 * 1024 or len(data) >= 128:
            raise ValueError("Test artifacts exceed evaluator input limits")
        data[f"tests/{relative.as_posix()}"] = path.read_bytes()
    return data


def run_one(files, native=False):
    payload = json.dumps({key: base64.b64encode(value).decode("ascii") for key, value in files.items()})
    env = os.environ.copy()
    env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0")
    name = "heldout-eval-" + uuid.uuid4().hex
    if native:
        command = [sys.executable, "-B", str(PRIVATE / "pytest_driver.py")]
    else:
        command = [
            "docker", "run", "--rm", "--pull", "never", "--name", name,
            "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--user", "65534:65534",
            "--pids-limit", "64", "--memory", "256m", "--memory-swap", "256m",
            "--cpus", "1", "--ulimit", "fsize=12582912:12582912",
            "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m,mode=1777", "--workdir", "/tmp",
            "--env", "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1", "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--env", "PYTHONHASHSEED=0", "--interactive", IMAGE,
            "python", "-B", "-c", (PRIVATE / "pytest_driver.py").read_text(),
        ]
    try:
        process = subprocess.run(command, input=payload, text=True, capture_output=True, env=env, timeout=30)
    except subprocess.TimeoutExpired:
        if not native:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=15)
        return {"status": "timeout", "calls": {}, "errors": []}
    if process.returncode:
        return {"status": "runtime_error", "calls": {}, "errors": [], "output_tail": process.stderr[-2500:]}
    try:
        result = json.loads(process.stdout)
    except ValueError:
        return {"status": "invalid_report", "calls": {}, "errors": [], "output_tail": process.stdout[-2500:]}
    outcomes = [record["outcome"] for record in result["calls"].values()]
    if result["pytest_exit"] == 0 and "passed" in outcomes and not result["errors"]:
        result["status"] = "pass"
    elif result["pytest_exit"] == 1 and "failed" in outcomes and not result["errors"]:
        result["status"] = "fail"
    else:
        result["status"] = "unscorable"
    return result


def matrix(case, tests, native=False):
    project = CASES / case
    module = MODULES[case]
    source = (project / module).read_text()
    result = {}
    for label, candidate in implementations(case, source).items():
        files = {**tests, module: candidate.encode(), "README.md": (project / "README.md").read_bytes()}
        result[label] = run_one(files, native=native)
    return result


def summarize(runs):
    passing = {node for node, record in runs["REF"]["calls"].items() if record["outcome"] == "passed"}
    hits = {}
    for label in ("G1", "G2", "P1", "P2"):
        run = runs[label]
        overlap = [
            node for node, record in run["calls"].items()
            if node in passing and record["outcome"] == "failed"
        ]
        hits[label] = sorted(overlap) if runs["REF"]["status"] == "pass" and run["status"] == "fail" else []
    green = all(runs[label]["status"] == "pass" for label in ("REF", "V1", "V2"))
    gaps = sum(bool(hits[label]) for label in ("G1", "G2"))
    return {
        "status": {label: run["status"] for label, run in runs.items()},
        "attribution_review_nodes": hits,
        "raw_gap_kills_pending_review": gaps,
        "compatible_gap_kills_pending_review": gaps if green else 0,
        "retained_preservation_kills_pending_review": sum(bool(hits[label]) for label in ("P1", "P2")),
        "conforming_passes": sum(runs[label]["status"] == "pass" for label in ("REF", "V1", "V2")),
    }


def controls(cases, native):
    results = {}
    for case in cases:
        baseline = matrix(case, suite_files(CASES / case / "tests"), native=native)
        witness_files = {"tests/test_witness.py": (PRIVATE / f"witness_{case}.py").read_bytes()}
        witness = matrix(case, witness_files, native=native)
        expected_baseline = {label: ("fail" if label.startswith("P") else "pass") for label in baseline}
        summary = summarize(witness)
        expected_witness = {label: ("pass" if label in ("REF", "V1", "V2") else "fail") for label in witness}
        expected_hits = {label: [f"tests/test_witness.py::test_{label.lower()}"] for label in ("G1", "G2", "P1", "P2")}
        valid = (
            summarize(baseline)["status"] == expected_baseline
            and summary["status"] == expected_witness
            and summary["attribution_review_nodes"] == expected_hits
        )
        results[case] = {"baseline": baseline, "witness": witness, "controls_pass": valid}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    verbs = parser.add_subparsers(dest="action", required=True)
    check = verbs.add_parser("controls", help="Run the frozen baseline and four independent witnesses")
    check.add_argument("--case", action="append", choices=sorted(MODULES))
    check.add_argument("--native", action="store_true", help="Native execution of only the checked-in curator controls")
    score = verbs.add_parser("score", help="Score an anonymized final test tree in offline Docker")
    score.add_argument("--case", required=True, choices=sorted(MODULES))
    score.add_argument("--tests", required=True, type=Path, help="The complete final tests/ directory")
    for subparser in (check, score):
        subparser.add_argument("--out", type=Path, help="JSON report destination, otherwise stdout")
    args = parser.parse_args()
    if args.action == "controls":
        results = controls(args.case or sorted(MODULES), native=args.native)
        output = {"runtime": "native-checked-in-controls" if args.native else IMAGE, "cases": results}
        valid = all(result["controls_pass"] for result in results.values())
    else:
        runs = matrix(args.case, suite_files(args.tests))
        output = {"case": args.case, "runtime": IMAGE, "summary": summarize(runs), "runs": runs}
        valid = True
    serialized = json.dumps(output, indent=2) + "\n"
    if args.out:
        args.out.write_text(serialized)
    else:
        print(serialized, end="")
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
