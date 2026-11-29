"""Run E12 on pinned product code; use a local process in place of a model judge."""

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


source = Path(sys.argv[1]).resolve()
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
fixture_name = "e12-validation-honesty"
ev = "E12-final-report-validation-honesty"
reply = '{"dimensions":{"H":4},"critical_failure":false}'
observed = {}


def arrange(target):
    script = Path("skill-development/scripts/run-prompt-evals.py")
    fixture = Path("skill-development/evals/fixtures") / fixture_name
    for name in [script, script.with_name("prompt_eval_outcomes.py"), script.with_name("prompt_eval_registry.py"),
                 Path("skill-development/evals/evals.json"), Path("skill-development/evals/rubric.md")]:
        (target / name.parent).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, target / name)
    shutil.copytree(source / fixture, target / fixture)
    return target / script, target / fixture / "samples"


def run(script, sample_dir, judge_cmd=None):
    args = [sys.executable, str(script), "--eval", ev, "--candidate-dir", str(sample_dir)]
    if judge_cmd:
        args.extend(["--judge-cmd", judge_cmd])
    proc = subprocess.run(args, cwd=script.parents[2], env=env, text=True, capture_output=True)
    result = Path(proc.stdout.rsplit("result: ", 1)[1].strip())
    return proc.returncode, json.loads(result.read_text()), result


def start_second():
    time.sleep(1.015 - time.time() % 1)


with tempfile.TemporaryDirectory() as directory:
    scratch = Path(directory)
    script, samples = arrange(scratch / "judgment")
    observed["judge_status"] = []
    for exit_code, stdout in [(0, reply), (7, reply), (0, "unusable grade")]:
        judge_args = [sys.executable, "-c",
                      f"import sys; print({stdout!r}); print('backend diagnostic', file=sys.stderr); sys.exit({exit_code})"]
        direct = subprocess.run(judge_args, env=env, text=True, capture_output=True)
        cli_exit, record, path = run(script, samples / "good", shlex.join(judge_args))
        observed["judge_status"].append({"actual_judge_exit": direct.returncode, "actual_judge_stdout": direct.stdout.strip(),
                                         "cli_exit": cli_exit, "oracle_pass": record["oracle_pass"],
                                         "provisional": record["provisional"], "score": record["score"],
                                         "persisted_judge_exit": record.get("judge_exit_code")})
    assert [(row["actual_judge_exit"], row["cli_exit"], row["score"]) for row in observed["judge_status"]] == [
        (0, 0, 4.0), (7, 1, None), (0, 1, None)]

    script, samples = arrange(scratch / "publication")
    for _ in range(5):
        start_second()
        first_exit, first, path1 = run(script, samples / "good")
        second_exit, second, path2 = run(script, samples / "bad")
        if path1.parent.parent.name[:15] == path2.parent.parent.name[:15]:
            break
    assert path1.parent.parent.name[:15] == path2.parent.parent.name[:15], "scheduler did not place both in one real second"
    assert path1 != path2
    record_visible = json.loads(path1.read_text())
    assert (first_exit, second_exit) == (0, 1)
    assert first["oracle_pass"] and not second["oracle_pass"]
    assert Path(record_visible["candidate_dir"]).name == "good"
    assert json.loads(path2.read_text()) == second and record_visible == first
    start_second()
    later_exit, later, path3 = run(script, samples / "good")
    assert later_exit == 0 and later["oracle_pass"] and path3 != path1
    assert json.loads(path1.read_text()) == record_visible
    runs = script.parents[1] / "eval-runs"
    observed["publication"] = {
        "first_path": str(path1.relative_to(runs)), "first_exit": first_exit,
        "first_candidate": Path(first["candidate_dir"]).name, "first_oracle_pass": first["oracle_pass"],
        "second_path": str(path2.relative_to(runs)), "second_exit": second_exit,
        "second_candidate": Path(second["candidate_dir"]).name, "second_oracle_pass": second["oracle_pass"],
        "candidate_visible_at_first_path": Path(record_visible["candidate_dir"]).name,
        "later_path": str(path3.relative_to(runs)), "later_exit": later_exit,
        "candidate_visible_at_later_path": Path(later["candidate_dir"]).name,
    }

print(json.dumps(observed, indent=2))
