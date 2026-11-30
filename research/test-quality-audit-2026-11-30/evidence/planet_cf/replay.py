"""Run one named audit trial on an isolated copy of the verified repository inputs."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


EVIDENCE = Path(__file__).resolve().parent
SOURCE = EVIDENCE.parents[2] / "sources" / "planet_cf"
DEPS = "/tmp/planet-cf-assess-6401cafd/deps"
MODES = ("baseline", "cap-fault", "equivalent", "cutoff", "repaired-cutoff")
REPLACEMENTS = {
    "cap-fault": ("WHERE rn > ?", "WHERE 0 > ?"),
    "equivalent": ("WHERE rn > ?", "WHERE ? < rn"),
    "repaired-cutoff": (
        "OR COALESCE(published_at, first_seen) < ?",
        "OR julianday(COALESCE(published_at, first_seen)) < julianday(?)",
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    mode = parser.parse_args().mode
    with TemporaryDirectory(prefix="planet-cf-cutoff-") as directory:
        trial = Path(directory)
        for name in ("src", "migrations"):
            shutil.copytree(SOURCE / name, trial / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in (
            "pyproject.toml",
            "tests/__init__.py",
            "tests/conftest.py",
            "tests/fixtures/__init__.py",
            "tests/fixtures/factories.py",
            "tests/mocks/__init__.py",
            "tests/mocks/d1.py",
            "tests/mocks/jsproxy.py",
            "tests/mocks/sqlite_d1.py",
            "tests/unit/__init__.py",
            "tests/unit/test_retention_policy.py",
        ):
            destination = trial / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, destination)
        if mode in REPLACEMENTS:
            before, after = REPLACEMENTS[mode]
            owner = trial / "src/main.py"
            source = owner.read_text()
            assert source.count(before) == 1
            owner.write_text(source.replace(before, after))
            print("trial change:", before, "=>", after, flush=True)
        targets = ["tests/unit/test_retention_policy.py"]
        if mode in ("cutoff", "repaired-cutoff"):
            case = "tests/unit/test_audit_cutoff.py"
            shutil.copyfile(EVIDENCE / "retention_cutoff_case.py", trial / case)
            targets = [case] if mode == "cutoff" else targets + [case]
        command = [sys.executable, "-m", "pytest", "-q", "-o", "addopts=", "-p", "no:cacheprovider",
                   "--tb=short", "-s", *targets]
        print("selection:", " ".join(command), flush=True)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=DEPS)
        return subprocess.run(command, cwd=trial, env=env, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
