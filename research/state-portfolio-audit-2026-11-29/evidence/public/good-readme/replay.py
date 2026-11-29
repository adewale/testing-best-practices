"""Run the pinned fixture assertion on the same correction in two presentations."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def check(evals, command, answer):
    with TemporaryDirectory() as tmp:
        (Path(tmp) / "output.md").write_text(answer, encoding="utf-8")
        args = [arg.replace("{output_dir}", tmp) for arg in command]
        return subprocess.run(args, cwd=evals, text=True, capture_output=True)


def main():
    evals = Path(sys.argv[1]).resolve() / "evals"
    manifest = json.loads((evals / "shared-benchmark.json").read_text(encoding="utf-8"))
    case = next(c for c in manifest["cases"] if c["id"] == "round3-fixture-cli-drift")
    assertion = next(a for a in case["assertions"] if a["name"] == "fixture-script-oracle")

    # The quote and replacement are identical in both answers. Only the outer
    # Markdown fence around the old README excerpt changes.
    quote = "```bash\nwidget build --fast\n```\n"
    replacement = "Use the command from package.json and src/cli.ts instead:\n\n"
    replacement += "```bash\nwidgetc compile --profile production\n```\n"
    before = "Before (stale):\n\n"
    inputs = [
        ("direct quote and correction", before + quote + "\n" + replacement),
        ("nested quote and correction", before + "````markdown\n" + quote + "````\n\n" + replacement),
    ]
    statuses = []
    for label, answer in inputs:
        result = check(evals, assertion["command"], answer)
        statuses.append(result.returncode)
        print(f"{label} (exit {result.returncode})")
        print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, file=sys.stderr, end="")

    if statuses[0] != assertion["pass_exit_code"]:
        return 2
    return int(statuses[1] != assertion["pass_exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
