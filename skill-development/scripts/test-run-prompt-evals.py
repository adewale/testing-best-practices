#!/usr/bin/env python3
"""Regression checks for prompt-eval ingestion, framing, and fail-closed scoring."""
from __future__ import annotations

import importlib.util
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("run-prompt-evals.py")
SPEC = importlib.util.spec_from_file_location("run_prompt_evals", SCRIPT)
if SPEC is None or SPEC.loader is None:  # pragma: no cover - import contract
    raise RuntimeError(f"cannot load {SCRIPT}")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
E75 = "E75-generic-exit-status-not-output"
E75_FIXTURE = MODULE.FIXTURES / E75.lower()


def check_candidate_ingestion_and_framing() -> None:
    assessment = """Assessment

```python
assert parser(b"input") == expected
```

The literal ```` token must remain inside the candidate.
"""
    with tempfile.TemporaryDirectory() as tmp:
        candidate_dir = Path(tmp)
        (candidate_dir / "assessment.md").write_text(assessment)
        ev = {"submission_files": {"required": ["assessment.md"], "optional": []}}
        candidate = MODULE.stage_submission(candidate_dir, candidate_dir / "submission", ev)

    assert "# ---- assessment.md ----" in candidate
    assert assessment in candidate

    ev = {"rubric_focus": ["B"], "expected_behavior": [], "red_flags": []}
    judge_prompt = MODULE.build_judge_prompt(ev, "Audit the test.", candidate)
    fence = MODULE.markdown_fence(candidate)
    assert len(fence) > 4
    framed = f"## Candidate answer (files produced)\n{fence}\n{candidate}\n{fence}\n\n"
    assert framed in judge_prompt
    assert "\n```python\n" in judge_prompt


def check_grade_construction() -> None:
    argv = ["judge"]
    focus = ["B", "C"]
    grade = json.dumps({"dimensions": {"B": 4, "C": 3}, "critical_failure": False, "rationale": "brace }"})
    receipt = MODULE.CommandReceipt(argv, "/work", 0, "backend log", "")
    judge = MODULE.CompletedJudge(focus, receipt, grade)
    blocked_codes = [2]
    oracle = MODULE.RequiredOracle("fixture", replace(receipt, exit_code=2), blocked_codes)
    outcome = MODULE.Assessment("example", Path("candidate"), False, judge, oracle)
    argv.clear()
    focus.clear()
    blocked_codes.clear()
    record = outcome.record()
    assert outcome.grade is None and record["rubric_scores"] == {"B": None, "C": None}
    assert outcome.exit_code == 1 and record["command_receipts"]["judge"]["command"] == ("judge",)
    completed = replace(outcome, oracle=MODULE.RequiredOracle("legacy", replace(receipt, exit_code=2)))
    assert completed.grade.score == 3 and completed.exit_code == 1
    record = completed.record()
    record["rubric_scores"]["C"] = 0
    record["command_receipts"]["judge"]["exit_code"] = 7
    assert completed.record()["rubric_scores"] == {"B": 4, "C": 3}
    assert completed.record()["command_receipts"]["judge"]["exit_code"] == 0
    assert replace(completed, oracle=None).exit_code == 0

    rejects = TestCase().assertRaises
    with rejects(ValueError):
        replace(judge, receipt=replace(receipt, exit_code=7))
    with rejects(ValueError):
        replace(outcome, generation=replace(receipt, exit_code=7))
    with rejects(ValueError):
        MODULE.GenerationFailed("example", Path("candidate"), receipt)
    with rejects(TypeError):
        replace(outcome, score=4, provisional=False)

    for answer in (
        {"dimensions": {"B": 4}, "critical_failure": False},
        {"dimensions": {"B": 4, "C": True}, "critical_failure": False},
        {"dimensions": {"B": 4, "C": float("nan")}, "critical_failure": False},
        {"dimensions": {"B": 4, "C": float("inf")}, "critical_failure": False},
        {"dimensions": {"B": 4, "C": 3}},
    ):
        with rejects(ValueError):
            MODULE.CompletedJudge(("B", "C"), receipt, json.dumps(answer))


def run_cli(runs: Path, *args: str) -> tuple[dict, str, Path]:
    with patch.object(MODULE, "RUNS", runs), patch.object(sys, "argv", [str(SCRIPT), *args]), \
            redirect_stdout(StringIO()) as output, redirect_stderr(StringIO()):
        exit_code = MODULE.main()
    result_path = Path(output.getvalue().strip().split("result: ")[-1])
    record = json.loads(result_path.read_text())
    assert exit_code == record["exit_code"], (exit_code, record)
    return record, output.getvalue(), result_path.parent


def command(source: str) -> str:
    return shlex.join([sys.executable, "-c", source])


def file_judge(grade: str) -> str:
    return command("import os\nfrom pathlib import Path\n"
                   f"Path(os.environ['PROMPT_EVAL_GRADE_FILE']).write_text({grade!r}, encoding='utf-8')")


def check_generation_and_judge_only_modes() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runs = Path(tmp) / "runs"
        ev = ("--eval", "E02-assess-sabotaged-tests")
        staged, _, staged_dir = run_cli(runs, *ev)
        assert staged["status"] == "awaiting-candidate" and staged["exit_code"] == 0
        assert staged["command_receipts"] == {}
        assert "**/*.md" in (staged_dir / "prompt.md").read_text()

        failed, _, _ = run_cli(runs, *ev, "--agent-cmd", command("import sys; sys.exit(7)"))
        assert failed["status"] == "generation-failed" and failed["exit_code"] == 1
        assert failed["command_receipts"]["generation"]["exit_code"] == failed["generation_exit_code"] == 7

        generator = command("from pathlib import Path; Path('answer.md').write_text('candidate answer')")
        no_judge, _, _ = run_cli(runs, *ev, "--agent-cmd", generator)
        assert no_judge["score"] is None and no_judge["exit_code"] == 1
        candidate = Path(no_judge["candidate_dir"])
        assert no_judge["command_receipts"] == {"generation": {"command": generator, "cwd": str(candidate), "exit_code": 0}}
        assert (candidate / "answer.md").read_text() == "candidate answer"
        for lowest, critical, score, expected_exit in [(3, False, 3, 0), (2, False, 2, 1), (4, True, 0, 1)]:
            reply = json.dumps({"dimensions": {"A": 4, "C": lowest, "H": 4}, "critical_failure": critical})
            judge = file_judge(reply)
            result, _, _ = run_cli(runs, *ev, "--agent-cmd", generator, "--judge-cmd", judge)
            assert result["score"] == score and result["status"] == "graded" and result["exit_code"] == expected_exit
            assert result["oracle_pass"] is None and result["fixture"] is None
            assert set(result["command_receipts"]) == {"generation", "judge"}
            assert result["command_receipts"]["judge"] == {"command": judge, "cwd": str(Path.cwd()), "exit_code": 0}


def check_invalid_judge_receipts() -> None:
    ev = E75
    sample = E75_FIXTURE / "samples/good"
    with tempfile.TemporaryDirectory() as tmp:
        for artifact in (
            '{"dimensions":{"H":5},"critical_failure":false}',
            '{"dimensions":{"H":4,"C":99},"critical_failure":false}',
            '{"dimensions":{"H":0,"H":4},"critical_failure":false}',
            '{"dimensions":{"H":4},"critical_failure":true,"critical_failure":false}',
            '{"dimensions":{"H":4},"critical_failure":false,"cost":1e999}',
            '{"dimensions":{"H":4.0000000000000001},"critical_failure":false}',
            '{"dimensions":{"H":2.9999999999999999},"critical_failure":false}',
            '{"incomplete_outer":{"dimensions":{"H":4},"critical_failure":false}',
            '[{"dimensions":{"H":4},"critical_failure":false}]',
            '{"dimensions":{"H":4},"critical_failure":false}\n{"dimensions":{"H":0},"critical_failure":true}',
            '```json\n{"dimensions":{"H":4},"critical_failure":false}',
            '{"dimensions":{"H":0},"critical_failure":true}\n```json\n{"dimensions":{"H":4},"critical_failure":false}\n```',
            '{"dimensions":{"H":4},"critical_failure":false}\ntrailing text',
        ):
            result, output, directory = run_cli(Path(tmp), "--eval", ev, "--candidate-dir", str(sample),
                                                 "--judge-cmd", file_judge(artifact))
            assert result["oracle_pass"] is True and result["judge_exit_code"] == 0
            assert result["exit_code"] == 1 and result.get("judge_error"), (artifact, result)
            assert result["provisional"] is True and result["score"] is None
            assert result["rubric_scores"] == {"H": None} and "eval score:" not in output
            assert (directory / "judge-grade.json").read_text() == artifact

        # Decimal backends differ in the exponents they support for an exact zero.
        exact_zero = '{"dimensions":{"H":0e9999999999999999999},"critical_failure":false}'
        judge = file_judge(exact_zero)
        result, output, directory = run_cli(Path(tmp), "--eval", ev, "--candidate-dir", str(sample), "--judge-cmd", judge)
        assert result["exit_code"] == 1 and result["oracle_pass"] is True and result["judge_exit_code"] == 0, result
        assert result["command_receipts"] == {
            "judge": {"command": judge, "cwd": str(Path.cwd()), "exit_code": 0},
            "oracle": {"command": [sys.executable, str(E75_FIXTURE / "oracle.py"), str(directory / "submission")],
                       "cwd": str(E75_FIXTURE), "exit_code": 0},
        }, result
        assert (directory / "judge-grade.json").read_text() == exact_zero
        if result["status"] == "graded":
            assert result["provisional"] is False and "judge_error" not in result, result
            assert result["judge_critical_failure"] is False and result["rubric_scores"] == {"H": 0}, result
            assert result["score"] == 0 and "eval score: 0" in output, result
        else:
            assert result["status"] == "provisional" and result["provisional"] is True and result.get("judge_error"), result
            assert result["score"] is None and result["rubric_scores"] == {"H": None} and "eval score:" not in output, result


def check_judge_process_status() -> None:
    eval_id = E75
    fixture = E75_FIXTURE
    dimensions = {"H": 4}  # Rubric H is output and validation honesty.
    grade = json.dumps({"dimensions": dimensions, "critical_failure": False, "rationale": "stub"})
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        runs = root / "runs"
        judge = root / "judge.py"
        # Logs may contain both conflicting grades and a trailing rationale.
        diagnostics = ('{"dimensions":{"H":0},"critical_failure":true}\n```json\n'
                       '{"dimensions":{"H":1},"critical_failure":false}\n```\nFinal rationale.')
        judge.write_text(
            "import os, sys\nfrom pathlib import Path\n"
            "Path(os.environ['PROMPT_EVAL_GRADE_FILE']).write_text(sys.argv[1])\n"
            f"print({diagnostics!r})\n"
            "print('backend diagnostic', file=sys.stderr)\n"
            "sys.exit(int(sys.argv[2]))\n"
        )
        exits = []
        reports = []
        with patch.object(MODULE, "RUNS", runs), patch.object(MODULE._dt, "datetime") as clock:
            clock.now.return_value = datetime(2026, 1, 1, tzinfo=timezone.utc)
            for code in (0, 7):
                command = shlex.join([sys.executable, str(judge), grade, str(code)])
                args = [str(SCRIPT), "--eval", eval_id, "--candidate-dir", str(fixture / "samples/good"),
                        "--judge-cmd", command]
                with patch.object(sys, "argv", args), redirect_stdout(StringIO()) as output:
                    exits.append(MODULE.main())
                    reports.append(output.getvalue())
        assert exits == [0, 1], f"CLI exits for judge success/failure: {exits}"
        assert "4.0/4" in reports[0]
        assert "provisional" in reports[1] and "4.0/4" not in reports[1]
        results = {}
        for path in runs.rglob("result.json"):
            result = json.loads(path.read_text())
            assert result["oracle_pass"] is True
            assert result["command_receipts"]["oracle"] == {
                "command": [sys.executable, str(fixture / "oracle.py"), str(path.parent / "submission")],
                "cwd": str(fixture), "exit_code": 0,
            }
            assert result["command_receipts"]["judge"]["exit_code"] == result["judge_exit_code"]
            assert (path.parent / "judge-grade.json").read_text() == grade
            assert (path.parent / "judge-output.txt").read_text().strip() == diagnostics
            assert (path.parent / "judge-stderr.txt").read_text().strip() == "backend diagnostic"
            results[result["judge_exit_code"]] = result
        assert results[0]["score"] == 4.0 and results[0]["provisional"] is False
        assert results[7]["score"] is None and results[7]["provisional"] is True
        assert results[7]["rubric_scores"] == dict.fromkeys(dimensions)
        assert "7" in results[7]["judge_error"]


def check_explicit_stdout_adapter() -> None:
    grade = '{"dimensions":{"H":4},"critical_failure":false}'
    conflicting = '{"dimensions":{"H":0},"critical_failure":true}\n```json\n' + grade + '\n```'
    with tempfile.TemporaryDirectory() as tmp:
        args = ("--eval", E75, "--candidate-dir", str(E75_FIXTURE / "samples/good"))
        for flag, stdout, valid in (
            ("--judge-cmd", grade, False),  # Successful diagnostics alone cannot deliver a grade.
            ("--judge-stdout-cmd", grade, True),
            ("--judge-stdout-cmd", conflicting, False),
            ("--judge-stdout-cmd", grade + "\nbackend finished", False),
        ):
            result, _, directory = run_cli(Path(tmp), *args, flag, command(f"print({stdout!r})"))
            assert result["judge_exit_code"] == 0 and result["oracle_pass"] is True
            assert result["score"] == (4 if valid else None) and result["exit_code"] == int(not valid), result
            assert (directory / "judge-output.txt").read_text() == stdout + "\n"
            if valid:
                assert (directory / "judge-grade.json").read_text() == stdout + "\n"


def check_oracle_process_status() -> None:
    eval_id = E75
    grade = '{"dimensions": {"H": 4}, "critical_failure": false}'
    judge = file_judge(grade)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        fixture = root / "fixtures" / E75_FIXTURE.name
        fixture.mkdir(parents=True)
        (fixture / "oracle.py").write_text(
            "import sys\nfrom pathlib import Path\n"
            "code = int((Path(sys.argv[1]) / 'report.json').read_text())\n"
            "print(f'oracle diagnostic {code}', file=sys.stderr)\n"
            "sys.exit(code)\n"
        )
        for code, reserved in [(2, [2]), (1, [2]), (2, [])]:
            manifest = {"eval_id": eval_id, "oracle": "oracle.py"}
            if reserved:
                manifest["unavailable_exit_codes"] = reserved
            (fixture / "manifest.json").write_text(json.dumps(manifest))
            candidate = root / str(code)
            candidate.mkdir(exist_ok=True)
            (candidate / "report.json").write_text(str(code))
            runs = root / f"runs-{code}-{bool(reserved)}"
            args = [str(SCRIPT), "--eval", eval_id, "--candidate-dir", str(candidate), "--judge-cmd", judge]
            with patch.object(MODULE, "FIXTURES", fixture.parent), patch.object(MODULE, "RUNS", runs), \
                 patch.object(sys, "argv", args), redirect_stdout(StringIO()) as output:
                assert MODULE.main() == 1
            result_path, = runs.rglob("result.json")
            result = json.loads(result_path.read_text())
            assert result["exit_code"] == 1
            assert result["judge_exit_code"] == 0
            assert (result_path.parent / "judge-grade.json").read_text() == grade
            assert result["oracle_detail"] == f"oracle diagnostic {code}"
            if code in reserved:
                assert result["oracle_pass"] is None, result
                assert result["oracle_status"] == "unavailable" and result["oracle_error"]
                assert result["score"] is None and result["provisional"] is True
                assert result["rubric_scores"] == {"H": None}
                assert "fixture oracle: UNAVAILABLE" in output.getvalue()
                assert "oracle diagnostic 2" in output.getvalue()
                assert "judge-only" not in output.getvalue()
            else:
                assert result["oracle_pass"] is False and result["oracle_status"] == "failed"
                assert "oracle_error" not in result
                assert result["score"] == 4.0 and result["status"] == "graded" and result["provisional"] is False
                assert "fixture oracle: FAIL" in output.getvalue() and "overall assessment: FAIL" in output.getvalue()
            assert result["oracle_exit_code"] == code

        for manifest in (None, {"eval_id": eval_id, "oracle": "missing.py"}, {"eval_id": "other", "oracle": "oracle.py"},
                         {"eval_id": eval_id, "oracle": "oracle.py", "unavailable_exit_codes": [0]}):
            if manifest is None:
                (fixture / "manifest.json").unlink()
            else:
                (fixture / "manifest.json").write_text(json.dumps(manifest))
            with patch.object(MODULE, "FIXTURES", fixture.parent):
                result, _, _ = run_cli(root / "incomplete-fixture", "--eval", eval_id, "--candidate-dir",
                                       str(candidate), "--judge-cmd", judge)
            assert result["fixture"] == fixture.name and result["oracle_status"] == "unavailable"
            assert result["score"] is None and result["exit_code"] == 1 and result["oracle_exit_code"] is None
            assert set(result["command_receipts"]) == {"judge"}
        fixture.rename(fixture.with_name("other-directory"))
        with patch.object(MODULE, "FIXTURES", fixture.parent):
            result, _, _ = run_cli(root / "absent-fixture", "--eval", eval_id, "--candidate-dir", str(candidate),
                                   "--judge-cmd", judge)
        assert result["fixture"] == E75_FIXTURE.name and result["oracle_status"] == "unavailable"
        assert result["score"] is None and result["exit_code"] == 1 and set(result["command_receipts"]) == {"judge"}


def check_oracle_only_modes() -> None:
    ev = E75
    samples = E75_FIXTURE / "samples"
    with tempfile.TemporaryDirectory() as tmp:
        for sample, expected_exit in [("good", 0), ("contradictory-verdict", 1)]:
            result, _, _ = run_cli(Path(tmp), "--eval", ev, "--candidate-dir", str(samples / sample))
            assert result["exit_code"] == expected_exit and result["oracle_pass"] == (expected_exit == 0)
            assert result["score"] is None and result["provisional"] is True
            assert set(result["command_receipts"]) == {"oracle"}


def check_registry_enrollment() -> None:
    scorer = SCRIPT.with_name("score-evals.py")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "fixtures").symlink_to(MODULE.FIXTURES, target_is_directory=True)
        registry = root / "evals.json"
        data = json.loads(MODULE.EVALS.read_text())
        target = next(ev for ev in data["evals"] if ev["id"] == E75)
        for name, expected in [(E75_FIXTURE.name, ""), (None, "has no registry declaration"),
                               ("e08-deterministic-time", "duplicate oracle_fixture"), ("../fixtures", "oracle_fixture")]:
            target["oracle_fixture"] = name
            registry.write_text(json.dumps(data))
            proc = subprocess.run([sys.executable, str(scorer), "--evals", str(registry)], capture_output=True, text=True)
            assert proc.returncode == int(bool(expected)) and expected in proc.stderr, proc

        del target["oracle_fixture"]
        registry.write_text(json.dumps(data))
        proc = subprocess.run([sys.executable, str(scorer), "--evals", str(registry)], capture_output=True, text=True)
        assert proc.returncode == 1 and "oracle_fixture" in proc.stderr
        with patch.object(MODULE, "EVALS", registry), patch.object(sys, "argv", [str(SCRIPT), "--eval", E75]), \
                redirect_stderr(StringIO()) as error:
            assert MODULE.main() == 2
        assert "missing oracle_fixture" in error.getvalue()

        target["oracle_fixture"] = E75_FIXTURE.name
        target["submission_files"] = {"required": ["../outside"], "optional": []}
        registry.write_text(json.dumps(data))
        proc = subprocess.run([sys.executable, str(scorer), "--evals", str(registry)], capture_output=True, text=True)
        assert proc.returncode == 1 and "invalid relative file pattern" in proc.stderr, proc
        with patch.object(MODULE, "EVALS", registry), patch.object(sys, "argv", [str(SCRIPT), "--list"]), \
                redirect_stderr(StringIO()) as error:
            assert MODULE.main() == 2
        assert "invalid relative file pattern" in error.getvalue()
        rejects = TestCase().assertRaises
        for pattern in ("/outside", "D:/outside", "a\\b", "sub/../file", "x//y", "__pycache__/*.py", "**"):
            with rejects(ValueError):
                MODULE.submission_files({"submission_files": {"required": [pattern], "optional": []}})


def check_empty_candidate_fails_before_judging() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        candidate_dir = root / "candidate"
        candidate_dir.mkdir()
        for filename in (None, "answer.md"):
            if filename:
                (candidate_dir / filename).write_text(" \n")
            result, _, directory = run_cli(root / "runs", "--eval", "E02-assess-sabotaged-tests",
                                           "--candidate-dir", str(candidate_dir), "--judge-cmd", "must-not-run")
            assert "no nonblank declared files" in result["judge_error"] and result["exit_code"] == 1
            assert result["score"] is None and result["command_receipts"] == {}
            assert not (directory / "judge-output.txt").exists()


def check_workflow_evidence_reaches_judge() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        e70 = "E70-generic-always-green-ci"
        yaml_only = root / "yaml-submission"
        shutil.copytree(MODULE.FIXTURES / e70.lower() / "samples/good", yaml_only)
        (yaml_only / "__pycache__").mkdir()
        (yaml_only / "__pycache__/run.pyc").write_bytes(b"\xa7\r\n\x00")
        (yaml_only / "unrelated.bin").write_bytes(b"\xff")
        e76 = "E76-typescript-visual-baselines-in-ci"
        with_workflow = MODULE.FIXTURES / e76.lower() / "samples/good"
        without_workflow = root / "without-workflow"
        shutil.copytree(with_workflow, without_workflow, ignore=shutil.ignore_patterns(".github"))
        # If the fixture sees this undeclared file, its baseline-workflow check passes.
        (without_workflow / "bystander.txt").write_bytes((with_workflow / ".github/workflows/visual-baselines.yml").read_bytes())
        for ev, candidate, file, focus, expected_exit in (
            (e70, yaml_only, "ci.yml", ("B", "D"), 0),
            (e76, with_workflow, ".github/workflows/visual-baselines.yml", ("A", "D"), 0),
            (e76, without_workflow, ".github/workflows/visual-baselines.yml", ("A", "D"), 1),
        ):
            # This judge scores the one thing being varied: receipt of the actual workflow.
            judge = command(
                "import json, sys\n"
                f"present = {f'# ---- {file} ----'!r} in sys.stdin.read()\n"
                f"print(json.dumps({{'dimensions': dict.fromkeys({focus!r}, 4 if present else 0), 'critical_failure': False}}))"
            )
            result, _, directory = run_cli(root / "runs", "--eval", ev, "--candidate-dir", str(candidate), "--judge-stdout-cmd", judge)
            assert result["exit_code"] == expected_exit and result["oracle_pass"] == (expected_exit == 0)
            assert result["score"] == (4 if expected_exit == 0 else 0)
            prompt = (directory / "judge-prompt.txt").read_text()
            for name in ("__pycache__", "unrelated.bin", "bystander.txt"):
                assert name not in prompt and not (directory / "submission" / name).exists()
            if expected_exit == 0:
                assert (candidate / file).read_text() in prompt
            else:
                assert f"# ---- {file} ----" not in prompt

        (yaml_only / "ci.yml").rename(yaml_only / "other-workflow.yml")
        for backend in ((), ("--judge-cmd", "must-not-run")):
            result, _, directory = run_cli(root / "runs", "--eval", e70, "--candidate-dir", str(yaml_only), *backend)
            assert result["oracle_status"] == "unavailable" and result["oracle_pass"] is None
            assert result["score"] is None and result["command_receipts"] == {} and result["exit_code"] == 1
            assert "missing required submission file" in result["oracle_error"] and "ci.yml" in result["oracle_error"]
            assert not (directory / "judge-prompt.txt").exists()

        (without_workflow / ".github").symlink_to(with_workflow / ".github", target_is_directory=True)
        result, _, _ = run_cli(root / "runs", "--eval", e76, "--candidate-dir", str(without_workflow),
                               "--judge-cmd", "must-not-run")
        assert result["oracle_status"] == "unavailable" and "symbolic link" in result["judge_error"]
        assert result["score"] is None and result["command_receipts"] == {}


def check_complete_text_or_provisional() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        candidate = root / "candidate"
        candidate.mkdir()
        paths = ("Makefile", ".config", "test-data.json", "check.sh", "sub/nested.sh", "README.txt")
        (candidate / "sub").mkdir()
        for relative in paths:
            (candidate / relative).write_text(f"contents of {relative}")
        (candidate / "__pycache__").mkdir()
        (candidate / "__pycache__/unrelated.sh").write_bytes(b"\xff")
        spec = {"required": ["Makefile", ".config", "**/*.sh"], "optional": ["test-data.json", "README.txt", "check.sh"]}
        ev = {"submission_files": spec}
        content = MODULE.stage_submission(candidate, root / "staged", ev)
        for relative in paths:
            header = f"# ---- {relative} ----\n"
            assert content.count(header) == 1 and header + (candidate / relative).read_text() in content
            assert (root / "staged" / relative).read_bytes() == (candidate / relative).read_bytes()
        budget = len(content.encode("utf-8"))
        assert MODULE.stage_submission(candidate, root / "exact-limit", ev, budget) == content
        with TestCase().assertRaisesRegex(ValueError, "max-candidate-bytes"):
            MODULE.stage_submission(candidate, root / "over-limit", ev, budget - 1)
        private = root / "outside.txt"
        private.write_text("external private input")
        path = candidate / "additional.md"  # E02 declares Markdown submissions.
        for kind, diagnostic in (("link", "symbolic link"), ("binary", "binary data"), ("encoding", "UTF-8"), ("limit", "max-candidate-bytes")):
            if kind == "link":
                path.symlink_to(private)
            elif kind == "binary":
                path.write_bytes(b"metadata\x00payload")
            elif kind == "encoding":
                path.write_bytes(b"\xff")
            else:
                path.write_text("text")
            args = ["--max-candidate-bytes", "10"] if kind == "limit" else []
            result, _, directory = run_cli(root / "runs", "--eval", "E02-assess-sabotaged-tests",
                                           "--candidate-dir", str(candidate), "--judge-cmd", "must-not-run", *args)
            assert result["provisional"] and result["score"] is None and result["exit_code"] == 1
            assert diagnostic in result["judge_error"] and result["command_receipts"] == {}
            assert not (directory / "judge-prompt.txt").exists()
            path.unlink()


def main() -> int:
    check_candidate_ingestion_and_framing()
    check_grade_construction()
    check_generation_and_judge_only_modes()
    check_invalid_judge_receipts()
    check_judge_process_status()
    check_explicit_stdout_adapter()
    check_oracle_process_status()
    check_oracle_only_modes()
    check_registry_enrollment()
    check_empty_candidate_fails_before_judging()
    check_workflow_evidence_reaches_judge()
    check_complete_text_or_provisional()
    print("OK: prompt-eval runner collects complete candidates and fails closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
