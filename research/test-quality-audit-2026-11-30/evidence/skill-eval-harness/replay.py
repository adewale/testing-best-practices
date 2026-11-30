"""Replay offline against the frozen checkout, using private copies of the imported modules."""

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources" / "skill-eval-harness"
PROMPT = "For parcel P-204, calculate the total number of items in 6 boxes of 7 items. Include the parcel ID."
ID = {"name": "parcel-id", "type": "regex", "pattern": "P-[0-9]{3}"}
TOTAL = {"name": "total", "type": "regex", "pattern": r"\b42\b"}
QUESTION = {"name": "calculation", "type": "judge", "rubric": ["The answer gives the correct item total."]}


def command(cwd, *args):
    invocation = [sys.executable, *map(str, args)]
    result = subprocess.run(invocation, cwd=cwd, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                            capture_output=True, text=True, timeout=45)
    print("$", shlex.join(invocation).replace(str(cwd), "CHECKOUT"))
    print("exit", result.returncode)
    if result.stderr.strip():
        print(result.stderr.strip())
    return result


def stub(fail):
    # The CLI formats the task JSON in a distinct final paragraph after its output schema.
    task = json.loads(sys.stdin.read().rsplit("\n\n", 1)[1])
    hit = bool(re.search(r"\b42\b", task["candidate_output"]))
    print(json.dumps({"passed": hit, "rationale": "The submitted answer includes the total." if hit
                      else "The submitted answer omits the total."}))
    return 7 if fail else 0


def replay(candidate):
    with tempfile.TemporaryDirectory(prefix="skill-eval-known-answer-") as td:
        scratch = Path(td)
        checkout = scratch / "checkout"
        (checkout / "tests").mkdir(parents=True)
        for path in SOURCE.glob("*.py"):
            shutil.copy2(path, checkout / path.name)
        for name in ["helpers.py", "test_eval_health.py", "test_grading.py"]:
            shutil.copy2(SOURCE / "tests" / name, checkout / "tests" / name)
        cli = checkout / "skill_benchmark.py"
        if candidate:
            old = ('        gates = [a for a in case.get("assertions", []) or []\n'
                   '                 if a.get("type") in OBJECTIVE_ASSERTIONS\n'
                   '                 and assertion_severity(a) in {"gate", "critical"}]')
            new = ('        gates = [a for a in case.get("assertions", []) or []\n'
                   '                 if assertion_severity(a) in {"gate", "critical"}]')
            code = cli.read_text(encoding="utf-8")
            assert code.count(old) == 1
            cli.write_text(code.replace(old, new), encoding="utf-8")
            print("scratch change: include every gate/critical assertion in null-check eligibility")
        native = command(checkout, "-m", "unittest", "discover", "-s", "tests", "-p", "test_eval_health.py", "-v")
        native.check_returncode()
        score_test = command(checkout, "-m", "unittest", "discover", "-s", "tests", "-p", "test_grading.py",
                             "-k", "test_p2_soft_judge_failure_leaves_combined_rate", "-v")
        score_test.check_returncode()

        examples = {
            "all-text-good": [ID, TOTAL],
            "all-text-echo-passes": [ID],
            "mixed-gate": [ID, {**QUESTION, "severity": "gate"}],
            "mixed-critical": [ID, {**QUESTION, "severity": "critical"}],
            "soft-judge": [ID, {**QUESTION, "severity": "soft"}],
        }
        expected = {"all-text-good": (0, 1, []), "all-text-echo-passes": (1, 1, ["parcel"]),
                    "mixed-gate": (0, 0, []), "mixed-critical": (0, 0, []),
                    "soft-judge": (1, 1, ["parcel"])}
        for label, assertions in examples.items():
            workspace = scratch / label
            (workspace / "skill").mkdir(parents=True)
            (workspace / "skill" / "SKILL.md").write_text("---\nname: parcels\ndescription: Count items.\n---\n", encoding="utf-8")
            manifest = workspace / "evals" / "shared-benchmark.json"
            manifest.parent.mkdir()
            case = {"id": "parcel", "split": "tune", "kind": "behavior", "prompt": PROMPT, "assertions": assertions}
            manifest.write_text(json.dumps({"version": 1, "skill_name": "parcels", "skill_paths": ["skill/SKILL.md"],
                                            "variants": ["with_skill", "without_skill"], "cases": [case], "ablations": []}), encoding="utf-8")
            audit = workspace / "audit.json"
            print("\n", label, flush=True)
            audited = command(checkout, cli, "audit-manifest", manifest, "--fail-on", "null-answer-passes", "--out", audit)
            if not audit.exists():
                audited.check_returncode()
                raise RuntimeError("Audit wrote no report")
            report = json.loads(audit.read_text(encoding="utf-8"))
            mark = next(m for m in report["eval_health"]["marks"] if m["id"] == "grader-correct")
            print("audit", json.dumps({"known_answer_check": report["known_answer_check"], "mark": mark,
                                       "null_finding": [f for f in report["findings"] if f["kind"] == "null-answer-passes"]}))
            seen = (audited.returncode, report["known_answer_check"]["null_answers_checked"],
                    report["known_answer_check"]["null_answer_passes"])
            print("contract", label, "expected", expected[label], "observed", seen,
                  "MATCH" if seen == expected[label] else "MISMATCH")
            if candidate:
                assert seen == expected[label]
            if label != "mixed-gate" or candidate:
                continue

            runs = workspace / "runs"
            for arm, answer in [("with_skill", "In parcel P-204 there are 42 items altogether."),
                                ("without_skill", PROMPT)]:
                target = runs / "parcel" / arm / "output.md"
                target.parent.mkdir(parents=True)
                target.write_text(answer, encoding="utf-8")
            for mode in ("healthy", "failed"):
                judged = workspace / (mode + "-verdicts.jsonl")
                judge_cmd = shlex.join([sys.executable, str(Path(__file__).resolve()), "--judge", mode])
                command(checkout, cli, "judge", manifest, "--runs", runs, "--judge-cmd", judge_cmd, "--out", judged).check_returncode()
                observed = [json.loads(line) for line in judged.read_text(encoding="utf-8").splitlines()]
                print("judge", mode, json.dumps([{k: r.get(k) for k in ("variant", "passed", "returncode", "judge_observation_complete", "availability", "parse_error")} for r in observed]))
                assert len(observed) == 2
                assert all(row["returncode"] == (0 if mode == "healthy" else 7) for row in observed)
                grades = workspace / (mode + "-grades.json")
                command(checkout, cli, "grade", manifest, "--runs", runs, "--judge-results", judged, "--out", grades).check_returncode()
                graded = json.loads(grades.read_text(encoding="utf-8"))
                for row in graded["results"]:
                    fields = {k: row.get(k) for k in ["variant", "grading_availability", "deferred_judge_tasks", "combined_passed", "combined_total", "combined_pass_rate", "execution_valid"]}
                    fields["checks"] = [{k: a.get(k) for k in ("name", "passed", "severity", "availability")}
                                        for a in row["assertions"] + row["qualitative_assertions"]]
                    print("grade", mode, json.dumps(fields))
                    if mode == "healthy":
                        assert row["grading_availability"] == "complete"
                        assert fields["checks"][1]["passed"] == (row["variant"] == "with_skill")
                        assert fields["combined_pass_rate"] == (1 if row["variant"] == "with_skill" else 0.5)
                    else:
                        assert row["grading_availability"] == "partial" and row["deferred_judge_tasks"] == 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--judge", choices=("healthy", "failed"))
    parser.add_argument("--candidate", action="store_true", help="replay with a one-condition edit in the private scratch copy")
    args = parser.parse_args()
    if args.judge:
        raise SystemExit(stub(args.judge == "failed"))
    replay(args.candidate)
