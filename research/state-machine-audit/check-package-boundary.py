#!/usr/bin/env python3
"""Replay the real install and registry checks from both sides of admission."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}


def main():
    rows = []

    def observe(case, relative, expected, *args):
        command = [sys.executable, str(ROOT / relative), *map(str, args)]
        process = subprocess.run(command, cwd=ROOT, env=ENV, capture_output=True, text=True)
        rows.append({"case": case, "command": command, "exit": process.returncode,
                     "stdout": process.stdout, "stderr": process.stderr})
        if process.returncode != expected:
            raise AssertionError(f"{case}: expected {expected}, got {process.returncode}")

    try:
        canonical = "scripts/check_install_boundary.py"
        audit = "skill-development/scripts/audit-best-practices.py"
        observe("installed guidance admitted", canonical, 0)
        observe("audit admits same installed guidance", audit, 0)
        # Only this unique, owned directory is removed; existing files are untouched.
        with tempfile.TemporaryDirectory(prefix=".boundary-control-", dir=ROOT / "testing-best-practices") as temp:
            forbidden = Path(temp) / "eval-runs"
            forbidden.mkdir()
            (forbidden / "result.json").write_text('{"fixture":"must not ship"}\n')
            observe("untracked run data rejected", canonical, 1)
            observe("audit rejects same untracked run data", audit, 1)

        scorer = "skill-development/scripts/score-evals.py"
        registry = ROOT / "skill-development/evals/evals.json"
        observe("current registry satisfies declared schema", scorer, 0, "--evals", registry)
        with tempfile.TemporaryDirectory(prefix="registry-shape-") as temp:
            directory = Path(temp)
            (directory / "fixtures").symlink_to(registry.parent / "fixtures", target_is_directory=True)
            for case in ["missing declaration", "unknown field", "wrong collection shape"]:
                data = json.loads(registry.read_text())
                if case == "missing declaration":
                    del data["evals"][0]["oracle_fixture"]
                elif case == "unknown field":
                    data["evals"][0]["unregistered_field"] = True
                else:
                    data["evals"] = "not a collection"
                path = directory / "evals.json"
                path.write_text(json.dumps(data))
                observe(case, scorer, 1, "--evals", path)
    finally:
        print(json.dumps(rows, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
