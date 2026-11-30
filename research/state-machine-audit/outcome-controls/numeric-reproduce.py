"""Check raw score admission around the upper bound and the passing threshold."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from reproduce import DEV, E75, ROOT, prepare, run_case

BASELINE = "f89e42e7a08551cb8db49dd94b32417fbef15f3a"
CASES = [
    ("above maximum rounds down", "4.0000000000000001"),
    ("below pass threshold rounds up", "2.9999999999999999"),
    ("valid fractional passing grade", "3.5"),
    ("valid fractional failing grade", "2.9"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"baseline_commit": BASELINE, "python": sys.version, "source_sha256": {}, "runs": {}}
    with tempfile.TemporaryDirectory(prefix="score-number-controls-") as temporary:
        for version in ["before", "after"]:
            suite = Path(temporary) / version
            hashes = prepare(suite, historical=False)
            if version == "before":
                for name in ["run-prompt-evals.py", "prompt_eval_outcomes.py", "prompt_eval_registry.py"]:
                    relative = DEV / "scripts" / name
                    original = subprocess.check_output(["git", "show", f"{BASELINE}:{relative}"], cwd=ROOT)
                    (suite / relative).write_bytes(original)
                    hashes[str(relative)] = hashlib.sha256(original).hexdigest()
            result["source_sha256"][version] = hashes
            for label, token in CASES:
                reply = '{"dimensions":{"H":' + token + '},"critical_failure":false}'
                result["runs"].setdefault(label, {})[version] = run_case(suite, label, E75, "good", reply)
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        with args.output.open("x") as output:
            output.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
