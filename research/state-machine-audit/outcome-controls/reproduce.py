"""Run the historical and working prompt CLIs on the same controlled submissions."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "a14d3531f5a501a22ba0999594056dad78249179"
DEV = Path("skill-development")
E70 = "E70-generic-always-green-ci"
E75 = "E75-generic-exit-status-not-output"
E76 = "E76-typescript-visual-baselines-in-ci"
E02 = "E02-assess-sabotaged-tests"
GOLD = '{"dimensions":{"H":4},"critical_failure":false}'
SIGNAL_SOURCE = "import os, signal\nos.kill(os.getpid(), signal.SIGTERM)\n"
JUDGE = """import json, os, sys
from pathlib import Path

prompt = sys.stdin.read()
reply = sys.argv[1]
if len(sys.argv) > 2:
    header, reference = sys.argv[2:]
    expected = f"# ---- {header} ----\\n" + Path(reference).read_text()
    grade = json.loads(reply)
    if expected not in prompt:
        grade["dimensions"] = dict.fromkeys(grade["dimensions"], 0)
    reply = json.dumps(grade)
grade_file = os.environ.get("PROMPT_EVAL_GRADE_FILE")
if grade_file:
    Path(grade_file).write_text(reply)
else:
    print(reply)
"""

# Changes to the E75 oracle/manifest follow the unmodified E75 controls.
CASES = [
    ("accepted report", E75, "good", GOLD),
    ("rejected report", E75, "bad", GOLD),
    ("out-of-range score", E75, "good", '{"dimensions":{"H":5},"critical_failure":false}'),
    ("unrequested score", E75, "good", '{"dimensions":{"H":4,"C":99},"critical_failure":false}'),
    ("duplicate dimension", E75, "good", '{"dimensions":{"H":0,"H":4},"critical_failure":false}'),
    ("malformed outer object", E75, "good", '{"outer":{"dimensions":{"H":4},"critical_failure":false}'),
    ("blank candidate", E02, "blank", '{"dimensions":{"A":4,"C":4,"H":4},"critical_failure":false}'),
    ("signaled required oracle", E75, "signal", GOLD),
    ("missing required manifest", E75, "no-manifest", GOLD),
    ("missing required directory", E75, "no-directory", GOLD),
    ("YAML-only workflow", E70, "good", '{"dimensions":{"B":4,"D":4},"critical_failure":false}'),
    ("included visual workflow", E76, "good", '{"dimensions":{"A":4,"D":4},"critical_failure":false}'),
    ("omitted visual workflow", E76, "no-workflow", '{"dimensions":{"A":4,"D":4},"critical_failure":false}'),
]


def prepare(suite: Path, historical: bool) -> dict:
    paths = [DEV / "scripts/run-prompt-evals.py", DEV / "evals/evals.json", DEV / "evals/rubric.md"]
    for ev in (E70, E75, E76):
        fx = DEV / "evals/fixtures" / ev.lower()
        paths.extend(fx / name for name in ("oracle.py", "manifest.json", "prompt.md"))
        names = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASE,
                                         str(fx / "samples/good")], cwd=ROOT, text=True)
        paths.extend(Path(name) for name in names.splitlines())
    paths.append(DEV / "evals/fixtures" / E75.lower() / "samples/bad/report.md")
    if not historical:
        paths.extend(DEV / "scripts" / name for name in ("prompt_eval_outcomes.py", "prompt_eval_registry.py"))
    hashes = {}
    for path in paths:
        # Keep the tasks, prose oracle and candidate inputs fixed across runner
        # versions. E75's new JSON task is a separate instrument calibration.
        frozen = historical or path.is_relative_to(DEV / "evals")
        contents = (subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT) if frozen
                    else (ROOT / path).read_bytes())
        if path == DEV / "evals/evals.json" and not historical:
            registry = json.loads(contents)
            policies = {row["id"]: row
                        for row in json.loads((ROOT / path).read_text())["evals"]}
            for row in registry["evals"]:
                row["oracle_fixture"] = policies[row["id"]]["oracle_fixture"]
                row["submission_files"] = policies[row["id"]]["submission_files"]
                if row["id"] == E75:
                    row["submission_files"] = {"required": ["report.md"], "optional": []}
            contents = (json.dumps(registry, indent=2) + "\n").encode()
        destination = suite / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(contents)
        hashes[str(path)] = hashlib.sha256(contents).hexdigest()
    (suite / "judge.py").write_text(JUDGE)
    return hashes


def run_case(suite: Path, label: str, ev: str, variant: str, reply: str) -> dict:
    fixture = suite / DEV / "evals/fixtures" / ev.lower()
    candidate = fixture / "samples" / ("bad" if variant == "bad" else "good")
    judge = [sys.executable, str(suite / "judge.py"), reply]
    if variant == "blank":
        candidate = suite / "blank"
        candidate.mkdir()
        (candidate / "answer.md").write_text("  \n")
    if variant == "signal":
        (fixture / "oracle.py").write_text(SIGNAL_SOURCE)
    if variant == "no-manifest":
        (fixture / "manifest.json").unlink()
    if variant == "no-directory":
        candidate = suite / "retained-candidate"
        shutil.copytree(fixture / "samples/good", candidate)
        fixture.rename(suite / "removed-fixture")
    if ev in (E70, E76):
        workflow = "ci.yml" if ev == E70 else ".github/workflows/visual-baselines.yml"
        judge.extend([workflow, str(candidate / workflow)])
        if variant == "no-workflow":
            candidate = suite / "without-workflow"
            shutil.copytree(fixture / "samples/good", candidate, ignore=shutil.ignore_patterns(".github"))

    cli = [sys.executable, str(suite / DEV / "scripts/run-prompt-evals.py"), "--eval", ev,
           "--candidate-dir", str(candidate), "--judge-cmd", shlex.join(judge)]
    proc = subprocess.run(cli, cwd=suite, text=True, capture_output=True, timeout=30)
    result_path = Path(proc.stdout.rsplit("result: ", 1)[-1].strip())
    if not result_path.is_file():
        raise RuntimeError(f"{label}: missing result.json (exit {proc.returncode}): {proc.stderr}")
    run = result_path.parent
    prompt = run / "judge-prompt.txt"
    transcript = prompt.read_bytes() if prompt.exists() else None
    receipt = {
        "command": cli, "exit_code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr,
        "result": json.loads(result_path.read_text()),
        "judge_stdout": (run / "judge-output.txt").read_text() if (run / "judge-output.txt").exists() else None,
        "judge_stderr": (run / "judge-stderr.txt").read_text() if (run / "judge-stderr.txt").exists() else None,
        "judge_input_files": re.findall(r"^# ---- (.+?) ----$", transcript.decode(), re.MULTILINE) if transcript else [],
        "judge_prompt_sha256": hashlib.sha256(transcript).hexdigest() if transcript else None,
    }
    # Only the ephemeral absolute directories and interpreter path are normalized.
    serialized = json.dumps(receipt).replace(str(run), "$RUN").replace(str(suite), "$SUITE").replace(sys.executable, "$PYTHON")
    return json.loads(serialized)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = {"baseline_commit": BASE, "python": sys.version.split()[0], "source_sha256": {},
              "control_fixture_revision": BASE,
              "scope": "Runner controls with frozen task/oracle/candidate inputs; E75 JSON-task calibration is separate.",
              "runs": {case[0]: {} for case in CASES}}
    with tempfile.TemporaryDirectory(prefix="prompt-outcome-controls-") as directory:
        for version in ("before", "after"):
            suite = Path(directory) / version
            report["source_sha256"][version] = prepare(suite, historical=(version == "before"))
            for case in CASES:
                report["runs"][case[0]][version] = run_case(suite, *case)
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        with args.output.open("x") as output:
            output.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
