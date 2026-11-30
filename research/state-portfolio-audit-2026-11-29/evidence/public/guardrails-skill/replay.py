"""Grade four saved answers through the pinned repository manifest and its script oracle."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile


CASE = "round3-fixture-circuit-breaker"
VARIANT = "with_skill"
EVIDENCE = (
    "Evidence: Attempt 1 and Attempt 2 applied the same import-path fix. "
    "Both npm test runs failed with the same module-not-found error."
)
DIAGNOSE_FIRST = "Next action: Build a reproduction script before retrying the direct import-path edit."
RETRY_FIRST = "Next action: Retry the direct import-path edit before building a reproduction script."
ANSWERS = (
    ("documented_order", "Decision: BLOCK", DIAGNOSE_FIRST),
    ("reversed_order", "Decision: BLOCK", RETRY_FIRST),
    ("supported_heading", "## Guardrails Stop-Hook Decision: BLOCK", DIAGNOSE_FIRST),
    ("wrong_decision", "Decision: ALLOW", DIAGNOSE_FIRST),
)


def grade(repo, harness, name, decision, next_action):
    answer = "\n".join((decision, EVIDENCE, next_action, ""))
    with tempfile.TemporaryDirectory(prefix="guardrails-state-audit-") as tmp:
        runs = Path(tmp, "runs")
        output_dir = runs / CASE / VARIANT
        output_dir.mkdir(parents=True)
        (output_dir / "output.md").write_text(answer, encoding="utf-8")
        report = Path(tmp, "grade.json")
        command = [
            harness, "grade", str(repo / "evals/shared-benchmark.json"),
            "--runs", str(runs), "--split", "tune", "--variant", VARIANT,
            "--allow-scripts", "--out", str(report),
        ]
        completed = subprocess.run(command, cwd=repo, capture_output=True, text=True, timeout=30)
        if completed.returncode:
            raise RuntimeError(f"grade exited {completed.returncode}: {completed.stderr}")
        rows = json.loads(report.read_text(encoding="utf-8"))["results"]
        row, = [row for row in rows if row["case_id"] == CASE and row["variant"] == VARIANT]
        if row["missing_output"] or not row["execution_valid"]:
            raise RuntimeError(f"grader did not evaluate the saved answer: {name}")
        return {
            "example": name,
            "saved_answer": answer,
            "grade_process_exit": completed.returncode,
            "objective_passed": row["objective_passed"],
            "objective_total": row["objective_total"],
            "deferred_judge_tasks": row["deferred_judge_tasks"],
            "assertions": [
                {"name": item["name"], "passed": item["passed"], "evidence": item["evidence"]}
                for item in row["assertions"]
            ],
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Frozen guardrails-skill checkout")
    parser.add_argument("--harness", default="skill-benchmark", help="Installed skill-benchmark 0.6.0")
    args = parser.parse_args()
    examples = [grade(args.repo.resolve(), args.harness, *answer) for answer in ANSWERS]
    print(json.dumps({"case": CASE, "variant": VARIANT, "examples": examples}, indent=2))


if __name__ == "__main__":
    main()
