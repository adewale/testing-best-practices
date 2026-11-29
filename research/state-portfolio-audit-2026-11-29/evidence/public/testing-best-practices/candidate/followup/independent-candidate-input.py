"""Exercise the real prompt-runner CLI on its own E70, E75, and E76 submissions."""

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


root = Path(sys.argv[1]).resolve()
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
rows = []


def run(repo, case, candidate, judge_requested=True):
    registry = json.loads((repo / "skill-development/evals/evals.json").read_text())["evals"]
    ev = next(e for e in registry if e["id"].startswith(f"{case}-"))
    reply = json.dumps({"dimensions": dict.fromkeys(ev["rubric_focus"], 4), "critical_failure": False})
    # A known-good rubric process isolates delivery of candidate evidence from judging quality.
    cmd = [sys.executable, str(repo / "skill-development/scripts/run-prompt-evals.py"),
           "--eval", ev["id"], "--candidate-dir", str(candidate)]
    if judge_requested:
        judge = shlex.join([sys.executable, "-c", f"import sys; sys.stdin.read(); print({reply!r})"])
        cmd.extend(["--judge-cmd", judge])
    proc = subprocess.run(cmd, cwd=repo, env=env, text=True, capture_output=True)
    result_path = Path(proc.stdout.rsplit("result: ", 1)[1].strip())
    record = json.loads(result_path.read_text())
    prompt_path = result_path.with_name("judge-prompt.txt")
    prompt = prompt_path.read_text() if prompt_path.exists() else None
    on_disk = sorted(p.relative_to(candidate).as_posix() for p in candidate.rglob("*") if p.is_file())
    row = {"eval": ev["id"], "candidate": candidate.name, "cli_exit": proc.returncode,
           "submitted_files_on_disk": on_disk,
           "status": record["status"], "score": record["score"], "oracle_pass": record["oracle_pass"],
           "oracle_detail": record.get("oracle_detail"), "judge_error": record.get("judge_error"),
           "command_receipts": sorted(record["command_receipts"]),
           "candidate_headers_in_judge_input": re.findall(r"^# ---- (.+?) ----$", prompt, re.M) if prompt else [],
           "judge_prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest() if prompt else None}
    assert row["cli_exit"] == record["exit_code"]
    rows.append(row)
    return row


with tempfile.TemporaryDirectory() as directory:
    repo = Path(directory) / "repo"
    shutil.copytree(root / "skill-development", repo / "skill-development")
    fixtures = repo / "skill-development/evals/fixtures"
    sample = lambda prefix: next(fixtures.glob(f"{prefix}-*")) / "samples/good"

    yaml_only = run(repo, "E70", sample("e70"))
    yaml_oracle_only = run(repo, "E70", sample("e70"), judge_requested=False)
    markdown = run(repo, "E75", sample("e75"))
    both = run(repo, "E76", sample("e76"))
    without_workflow = Path(directory) / "without-workflow"
    shutil.copytree(sample("e76"), without_workflow, ignore=shutil.ignore_patterns(".github"))
    missing = run(repo, "E76", without_workflow)

    assert yaml_only["oracle_pass"] and yaml_only["cli_exit"] == 0 and yaml_only["score"] == 4
    assert yaml_only["candidate_headers_in_judge_input"] == ["ci.yml"]
    assert yaml_only["command_receipts"] == ["judge", "oracle"]
    assert yaml_oracle_only["cli_exit"] == 0 and yaml_oracle_only["oracle_pass"]
    assert markdown["cli_exit"] == 0 and "report.md" in markdown["candidate_headers_in_judge_input"]
    assert (both["cli_exit"], missing["cli_exit"]) == (0, 1)
    assert (both["oracle_pass"], missing["oracle_pass"]) == (True, False)
    assert both["judge_prompt_sha256"] != missing["judge_prompt_sha256"]
    assert set(both["candidate_headers_in_judge_input"]) == set(both["submitted_files_on_disk"])
    assert set(missing["candidate_headers_in_judge_input"]) == set(missing["submitted_files_on_disk"])
    assert ".github/workflows/visual-baselines.yml" in both["candidate_headers_in_judge_input"]
    assert ".github/workflows/visual-baselines.yml" not in missing["candidate_headers_in_judge_input"]

print(json.dumps(rows, indent=2))
