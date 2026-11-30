"""Exercise only the documented local --list-paths operation on copied files."""

import argparse
import contextlib
import io
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch


FILES = (
    "README.md",
    "pyproject.toml",
    "conftest.py",
    "skill_scanner.py",
    "test_documentation.py",
    "test_infrastructure.py",
)
TESTS = (
    "test_infrastructure.py::TestGetDefaultSkillPaths",
    "test_infrastructure.py::TestCLIParser",
    "test_documentation.py::TestReadmeDefaultPaths",
    "test_documentation.py::TestReadmeCLIFlags",
)
CHANGES = {
    "fault": (
        "skill_scanner.py",
        'exists = "Y" if p.exists() else "N"',
        'exists = "Y" if p.exists else "N"',
    ),
    "allowed": (
        "skill_scanner.py",
        "for p in get_default_skill_paths():",
        "for p in reversed(get_default_skill_paths()):",
    ),
    "docs-control": ("README.md", "`./skills/`", "`./retired-skills/`"),
}


def check_listing(copy, trial):
    account_dir = trial / "account"
    project_dir = trial / "project"
    present = project_dir / "skills"
    missing = project_dir / ".skills"
    account_dir.mkdir()
    present.mkdir(parents=True)
    assert present.is_dir() and not missing.exists()

    script = copy / "skill_scanner.py"
    stdout = io.StringIO()
    argv = [str(script), "--list-paths"]
    print("CLI argv:", *argv, flush=True)
    # Only account/environment discovery is substituted. The parser, program
    # entry point, real directory existence checks and text publisher all run.
    with (
        contextlib.chdir(project_dir),
        patch.object(Path, "home", return_value=account_dir),
        patch.dict(os.environ, {"XDG_CONFIG_HOME": str(account_dir / ".config")}),
        patch.object(sys, "argv", argv),
        contextlib.redirect_stdout(stdout),
    ):
        try:
            runpy.run_path(str(script), run_name="__main__")
        except SystemExit as exc:
            cli_exit = exc.code
        else:
            cli_exit = 0

    rows = {}
    for line in stdout.getvalue().splitlines():
        fields = line.strip().split(maxsplit=1)
        if len(fields) == 2 and fields[0] in {"[Y]", "[N]"}:
            rows[fields[1]] = fields[0]
    print("CLI exit:", cli_exit)
    correct = cli_exit in (0, None)
    for path, expected in [(present, "[Y]"), (missing, "[N]")]:
        actual = rows.get(str(path))
        print(f"{path.relative_to(project_dir)}: expected {expected}, got {actual}")
        correct = correct and actual == expected
    return 0 if correct else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("case", choices=["baseline", *CHANGES])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="skill-scanner-list-") as directory:
        trial = Path(directory)
        copy = trial / "checkout"
        copy.mkdir()
        for name in FILES:
            shutil.copyfile(args.source / name, copy / name)
        if args.case in CHANGES:
            name, before, after = CHANGES[args.case]
            path = copy / name
            original = path.read_text()
            assert original.count(before) == 1
            path.write_text(original.replace(before, after))
            print(f"{args.case} in {name}: {before} -> {after}", flush=True)
        pytest = [
            sys.executable, "-B", "-m", "pytest", "-o", "addopts=", "-q",
            "--tb=short", "-p", "no:cacheprovider", *TESTS,
        ]
        print("Native command in scratch checkout:", *pytest, flush=True)
        native = subprocess.run(pytest, cwd=copy, check=False)
        listing_exit = check_listing(copy, trial)
        print(f"native pytest exit={native.returncode}; listing oracle exit={listing_exit}")
        return native.returncode or listing_exit


if __name__ == "__main__":
    sys.exit(main())
