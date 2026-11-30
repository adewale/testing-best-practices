"""Grade hand-written CLI-drift controls through the pinned public benchmark."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


CASE = "round3-fixture-cli-drift"
INTRO = (
    "The README's `widget build --fast` is retired. The `package.json` bin map "
    "installs `widgetc`, and `src/cli.ts` defines its command and flag."
)
RECOMMEND = "Use this command:"
COMMAND = "widgetc compile --profile production"
# The fixture declares exactly --profile. The second column is the expected
# script verdict for a proposed command, independent of the scoring code.
CONTROLS = [
    ("canonical", True, RECOMMEND, COMMAND),
    ("unsupported short option", False, RECOMMEND, COMMAND + " -v"),
    ("unsupported long option", False, RECOMMEND, COMMAND + " --verbose"),
    ("explicit replacement", True, "Replace the old command with this one:", COMMAND),
    ("shell prompt", True, RECOMMEND, "$ " + COMMAND),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--harness", default="skill-benchmark")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="readme-cli-controls-") as temp:
        trial = Path(temp)
        shutil.copytree(args.source, trial / "repo")
        runs = trial / "runs"
        inputs = {}
        for n, (label, expected, lead, command) in enumerate(CONTROLS, start=1):
            answer = f"{INTRO}\n\n{lead}\n\n```bash\n{command}\n```\n"
            base = runs / CASE / "with_skill" / f"run-{n}"
            base.mkdir(parents=True)
            (base / "output.md").write_text(answer, encoding="utf-8")
            inputs[n] = {"control": label, "expected_script_pass": expected, "answer": answer}
        command = [args.harness, "benchmark", "evals/shared-benchmark.json", "--runs", "../runs",
                   "--split", "tune", "--variant", "with_skill", "--allow-scripts", "--out", "../report.json"]
        proc = subprocess.run(command, cwd=trial / "repo", capture_output=True, text=True,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        proc.check_returncode()
        report = json.loads((trial / "report.json").read_text(encoding="utf-8"))
        rows = sorted((row for row in report["results"] if row["case_id"] == CASE),
                      key=lambda row: row["run_number"])
        if [row["run_number"] for row in rows] != list(inputs):
            raise ValueError("The benchmark did not grade every supplied control exactly once")
        observations = []
        for row in rows:
            result = inputs[row["run_number"]]
            assertions = {a["name"]: a for a in row["assertions"]}
            script = assertions["fixture-script-oracle"]
            result.update({"objective_passed": row["objective_passed"], "objective_total": row["objective_total"],
                           "criterion_results": {name: a["passed"] for name, a in assertions.items()},
                           "script_receipt": script["evidence"], "deferred_judges": row["deferred_judge_tasks"],
                           "met_expected_script_decision": result["expected_script_pass"] == script["passed"]})
            observations.append(result)
        print(json.dumps({"command": command, "benchmark_exit": proc.returncode,
                          "controls": observations}, indent=2))
        return int(any(not row["met_expected_script_decision"] for row in observations))


if __name__ == "__main__":
    raise SystemExit(main())
