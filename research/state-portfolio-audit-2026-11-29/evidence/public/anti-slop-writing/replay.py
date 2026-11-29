"""Replay the portfolio audit's mixed-score witness using only the two repository CLIs."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


FACTS = {
    "release": "Preview opens Tuesday.",
    "capacity": "The room seats twelve.",
    "owner": "Mira approves the guide.",
    "fee": "The ticket costs four dollars.",
    "deadline": "Comments close in March.",
    "format": "The export uses CSV.",
    "coverage": "The trial covers two schools.",
    "contact": "Sam handles rollout questions.",
}


def run(source, work, script, *args, expected=0):
    command = [sys.executable, str(source / "scripts" / script), *args]
    result = subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=30)
    print(f"{script} {' '.join(args)}  [exit {result.returncode}]")
    if result.returncode != expected:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def replay(source, work):
    cases = []
    judgments = []
    for cid, fact in FACTS.items():
        cases.append({
            "id": cid, "split": "holdout",
            "prompt": f"State this fact in two sentences. {fact}",
            "expected_output": "Two sentences that preserve the given fact.",
            "assertions": ["The response states the fact.", "The response has two sentences."],
            "graded_dimensions": [
                {"name": "fidelity", "scale": "1-5", "rubric": "Preserves the given fact."}
            ],
        })
        judgments.append({
            "id": cid, "suite": "suite.json", "split": "holdout",
            "pair_id": cid, "fact_condition": "not_declared",
            "assertions": [
                {"index": 1, "pass": True, "evidence": fact},
                {"index": 2, "pass": False, "evidence": fact},
            ],
            "graded_dimensions": [{"name": "fidelity", "score": 5, "evidence": fact}],
        })
    (work / "suite.json").write_text(json.dumps({"evals": cases}))
    judgment_file = work / "judgments.jsonl"
    judgment_file.write_text("".join(json.dumps(row) + "\n" for row in judgments))
    print(f"Both grades use the same {len(judgments)} judgments, SHA256 "
          f"{hashlib.sha256(judgment_file.read_bytes()).hexdigest()}")
    runner = "run_evals.py"
    run(source, work, runner, "prepare", "suite.json", "--out", "apply.json",
        "--judge-out", "judge.json")
    for mode, flags in [("binary", []), ("combined", ["--include-graded"])]:
        run(source, work, runner, "grade", "judgments.jsonl", "--worklist", "judge.json",
            *flags, "--out", f"{mode}.jsonl")
        first = rows(work / f"{mode}.jsonl")[0]
        print(f"  {mode} score={first['score']} "
              f"score_includes_graded={first.get('score_includes_graded', '(absent)')}")

    for before, after, expected in [
        ("binary", "binary", 1),
        ("combined", "combined", 1),
        ("binary", "combined", 0),
    ]:
        filename = f"{before}-{after}.jsonl"
        run(source, work, runner, "join", "--before", f"{before}.jsonl",
            "--after", f"{after}.jsonl", "--out", filename)
        pairs = rows(work / filename)
        print(f"  paired slots={len(pairs)}; first row={json.dumps(pairs[0], sort_keys=True)}")
        output = run(source, work, "score_delta.py", filename, "--holdout-only", expected=expected)
        print(output.strip())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="pinned anti-slop-writing checkout or source directory")
    source = parser.parse_args().source.resolve()
    with tempfile.TemporaryDirectory(prefix="anti-slop-scores-") as scratch:
        replay(source, Path(scratch))
