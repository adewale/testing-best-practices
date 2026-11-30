"""Run one accepted and one rejected E82 control via the staged Docker-backed CLI."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "skill-development/evals/fixtures/e82-python-state-stale-completion"
ID = "E82-python-state-stale-completion"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path, required=True, help="new output file; retained evidence is never overwritten")
args = parser.parse_args()
if args.output.exists():
    parser.error("use a new output file")

records = []
for kind in ("good", "starting-suite"):
    sample = FIXTURE / "samples" / kind
    cmd = [sys.executable, "skill-development/scripts/run-prompt-evals.py",
           "--eval", ID, "--candidate-dir", str(sample)]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=150)
    output = result.stdout + result.stderr
    result_path, = [Path(line.removeprefix("result: ")) for line in output.splitlines()
                    if line.startswith("result: ")]
    record = json.loads(result_path.read_text())
    passed = kind == "good"
    assert result.returncode == (0 if passed else 1) and record["oracle_pass"] == passed, output
    assert record.get("oracle_error") is None and record["score"] is None
    assert (result_path.parent / "submission/test_preview.py").is_file()
    records.append({"sample": kind, "command": cmd, "record": record, "result": str(result_path)})
    print(kind, record["oracle_status"], record["oracle_detail"], flush=True)

image = subprocess.run(["docker", "image", "inspect", "tbp-behavioral-oracles:local",
                        "--format", "{{.Id}}"], capture_output=True, text=True, check=True)
report = {"image": image.stdout.strip(), "model_trials": 0, "cases": records}
with args.output.open("x") as output:
    output.write(json.dumps(report, indent=2) + "\n")
