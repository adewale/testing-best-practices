"""Run the pinned scanner on four benign local discovery cases."""

import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


AUDIT = Path(__file__).resolve().parents[3]
SOURCE = AUDIT / "sources" / "skill_scanner"
CLI = SOURCE / "skill_scanner.py"


def auto_cli():
    # Substitute only the OS account's home directory. The working directory,
    # directory traversal, scanning, CLI parser and output use production code.
    account = Path(sys.argv[2])
    sys.argv = [str(CLI), "--json"]
    with patch.object(Path, "home", return_value=account):
        runpy.run_path(str(CLI), run_name="__main__")


def invoke(arguments, cwd, environment):
    completed = subprocess.run(
        [sys.executable, "-I", "-B", *arguments],
        cwd=cwd,
        env=environment,
        text=True,
        capture_output=True,
        check=False,
    )
    return completed, json.loads(completed.stdout)


def main():
    with TemporaryDirectory(prefix="scanner-discovery-") as directory:
        root = Path(directory)
        account = root / "account"
        project = root / "project"
        project.mkdir()
        manifest = account / ".claude" / "skills" / "benign" / "SKILL.md"
        manifest.parent.mkdir(parents=True)
        shutil.copyfile(SOURCE / "fixtures" / "skills" / "benign" / "SKILL.md", manifest)
        env = dict(os.environ, XDG_CONFIG_HOME=str(account / ".config"))

        rows = []
        one_manifest = list(account.rglob("SKILL.md")) == [manifest]
        for cwd in (project, account):
            run, data = invoke([__file__, "--auto", str(account)], cwd, env)
            rows.append({
                "cwd": cwd.name,
                "one_manifest_on_disk": one_manifest,
                "scanned_paths": [str(Path(p).relative_to(root)) for p in data["scanned_paths"]],
                "total_skills": data["total_skills"],
                "skills_with_issues": data["skills_with_issues"],
                "result_paths": [
                    str(Path(r["skill_path"]).relative_to(root)) for r in data["results"]
                ],
                "exit": run.returncode,
                "stderr": run.stderr,
            })
        if not one_manifest or rows[0]["total_skills"] != 1 or rows[0]["exit"]:
            raise RuntimeError(f"Single-skill control failed: {rows[0]}")
        duplicate = rows[1]["result_paths"] == rows[0]["result_paths"] * 2

        # Use exactly the same CLI arguments and filesystem path in both runs.
        explicit = [str(CLI), "selected", "--json"]
        selected = project / "selected"
        missing_before_scan = not selected.exists()
        missing, missing_data = invoke(explicit, project, env)
        selected.mkdir()
        empty_before_scan = selected.is_dir() and next(selected.iterdir(), None) is None
        empty, empty_data = invoke(explicit, project, env)
        if empty.returncode or empty_data["scanned_paths"] != ["selected"] or empty_data["results"]:
            raise RuntimeError(f"Empty directory control failed: {empty_data}")
        indistinguishable = (
            missing.stdout == empty.stdout
            and missing.stderr == empty.stderr
            and missing.returncode == empty.returncode
        )
        print(json.dumps({
            "automatic": rows,
            "explicit_path": {
                "missing_before_first_scan": missing_before_scan,
                "empty_directory_before_second_scan": empty_before_scan,
                "first_output": missing_data,
                "second_output": empty_data,
                "exit_codes": [missing.returncode, empty.returncode],
                "stderr": [missing.stderr, empty.stderr],
                "all_process_outputs_identical": indistinguishable,
            },
        }, indent=2))
        return int(duplicate or (missing_before_scan and empty_before_scan and indistinguishable))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--auto"]:
        auto_cli()
    else:
        sys.exit(main())
