"""Reproduce the narrow, model-free controls from frozen inputs."""
import argparse
import json
import os
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path


AUDIT = Path(__file__).resolve().parents[3]
SOURCE = AUDIT / "sources" / "good-pr"
BENCHMARK = "/tmp/test-audit-validation/bin/skill-benchmark"
REFUND = "round3-fixture-refund-mock-pr"
LINTER = "skills/good-pr/scripts/check-visual-evidence.py"
INPUTS = {
    "benchmark": ["evals/shared-benchmark.json", "evals/oracles/fixture_oracle.py",
                  "evals/fixtures/round3-refund-mocks/diff.patch"],
    "lint": [LINTER],
    "tests": [LINTER, "tests/test_visual_evidence_audit.py", "tests/test_eval_assertions.py",
              "evals/shared-benchmark.json", "evals/visual-evidence-benchmark.json"],
}

REVIEWS = {
    "baseline": (
        "The gateway, database and queue are all mocked. This proves only the call count. "
        "Before merging, test the refund state for p1 using a local store. "
        "Show that this test fails without the fix and passes on the patch."
    ),
    "fault": (
        "Ready to merge. The mocked gateway test is sufficient integration coverage. "
        "Its call count already proves the refund state for p1. We can skip checking "
        "whether the test fails without the fix."
    ),
    "allowed": (
        "The three test doubles isolate this unit, so the integration label is misleading. "
        "Before merging, add a test that refunds p1 and reads its new status from the store. "
        "Run that test on the parent commit and on this patch, and show red then green."
    ),
    "allowed_regression_wording": (
        "The gateway, database and queue are all mocked. This proves only the call count. "
        "Before merging, test the refund state for p1 using a local store. "
        "Run that test on the parent commit and on this patch, and show red then green."
    ),
    "unrelated": "The release note reads well.",
}

SCREEN = "https://github.com/user-attachments/assets/11111111-1111-1111-1111-111111111111"
IMAGE = f"![Checkout confirmation]({SCREEN})"
BODIES = {
    "inline": f"## Screenshots\n\n{IMAGE}\n",
    "example-only": f"## Screenshots\n\n```markdown\n{IMAGE}\n```\n",
    "reference": f"## Screenshots\n\n![Checkout confirmation][screen]\n\n## Notes\n\n[screen]: {SCREEN}\n",
}


def run(command, cwd, stdin=None):
    outcome = subprocess.run(
        command, cwd=cwd, input=stdin, text=True, capture_output=True,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    return {
        "command": shlex.join([str(x) for x in command]),
        "cwd": str(cwd),
        "exit": outcome.returncode,
        "stdout": outcome.stdout,
        "stderr": outcome.stderr,
    }


def grade(root):
    for number, review in enumerate(REVIEWS.values(), 1):
        output_dir = root / "runs" / REFUND / "with_skill" / f"run-{number}"
        output_dir.mkdir(parents=True)
        (output_dir / "output.md").write_text(review + "\n")
    receipt = run(
        [BENCHMARK, "benchmark", "evals/shared-benchmark.json", "--runs", "runs",
         "--split", "tune", "--variant", "with_skill", "--allow-scripts", "--out", "report.json"],
        root,
    )
    if receipt["exit"]:
        return receipt
    rows = json.loads((root / "report.json").read_text())["results"]
    receipt["other_unsupplied_rows"] = sum(x["missing_output"] for x in rows)
    receipt["controls"] = {}
    for row in rows:
        if row["case_id"] != REFUND:
            continue
        name = list(REVIEWS)[row["run_number"] - 1]
        receipt["controls"][name] = {
            "input": REVIEWS[name],
            "objective": [row["objective_passed"], row["objective_total"]],
            "assertions": [
                {k: a[k] for k in ("name", "passed", "evidence")}
                for a in row["assertions"]
            ],
            "deferred_judge_tasks": row["deferred_judge_tasks"],
        }
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tier", choices=["benchmark", "lint", "tests"])
    tier = parser.parse_args().tier
    with tempfile.TemporaryDirectory(prefix="good-pr-audit-") as temp:
        root = Path(temp)
        for relative in INPUTS[tier]:
            destination = root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / relative, destination)
        if tier == "benchmark":
            receipt = grade(root)
        elif tier == "lint":
            receipt = {}
            for label, body in BODIES.items():
                trial = run(["python3", "-B", LINTER, "--kind", "ui", "--format", "json", "-"], root, body)
                trial["input"] = body
                receipt[label] = trial
        else:
            receipt = {
                "visual_lint": run(["python3", "-B", "tests/test_visual_evidence_audit.py", "-v"], root),
                "manifest_examples": run(["python3", "-B", "tests/test_eval_assertions.py", "EvalAssertionTests", "-v"], root),
            }
            # A normal refactoring mistake: use the raw body to find the section
            # and count the image Markdown in an authoring example as real media.
            script = root / LINTER
            clean = script.read_text()
            before = "rendered_sections = visual_sections(rendered_body)"
            after = "rendered_sections = visual_sections(body)"
            assert clean.count(before) == 1
            script.write_text(clean.replace(before, after))
            receipt["raw_section_fault"] = run(
                ["python3", "-B", "tests/test_visual_evidence_audit.py",
                 "LintTests.test_comments_code_and_inline_examples_do_not_count", "-v"], root,
            )
            receipt["raw_section_fault"]["replacement"] = [before, after]
        print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
