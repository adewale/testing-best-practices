"""Run the repository's pytest reporter with small, offline outcome fixtures."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
import requests


SOURCE = Path(__file__).resolve().parents[3] / "sources" / "python-workers-issues"
FILES = {
    "pyproject.toml": "febac14d1f52c916fcebdc148dbf48100d6a2ff5",
    "tests/conftest.py": "233ec9b90d6033c1788ab9b0f68f90ba3a353bf9",
    "tests/test_examples.py": "c1af7192db4ebc214fe937e5e599f6604c867b60",
}
CASES = '''from test_examples import PlatformBugReproduced, active_issue

def test_healthy():
    assert 2 + 2 == 4

@active_issue("local status example")
def test_confirmed():
    raise PlatformBugReproduced("local status example")

@active_issue("local status example")
def test_resolved():
    assert 2 + 2 == 4

@active_issue("local status example")
def test_other_failure():
    raise ValueError("unrelated example failure")
'''
LOCAL_FIXTURES = '''import pytest

@pytest.fixture
def dev_server(tmp_path):
    return (tmp_path / "missing-local-fixture").read_bytes()

@pytest.fixture
def header_echo_server():
    return {"received": []}
'''
HEALTHY = "tests/report_cases.py::test_healthy"
CONFIRMED = "tests/report_cases.py::test_confirmed"
RESOLVED = "tests/report_cases.py::test_resolved"
OTHER = "tests/report_cases.py::test_other_failure"
SETUP = "tests/fixture_case/issue_case.py::test_5_sync_http_libraries"


def copy_sources(work):
    for name, expected_hash in FILES.items():
        raw = (SOURCE / name).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == expected_hash
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    (work / "tests/report_cases.py").write_text(CASES)
    nested = work / "tests/fixture_case"
    nested.mkdir()
    (nested / "conftest.py").write_text(LOCAL_FIXTURES)
    shutil.copyfile(work / "tests/test_examples.py", nested / "issue_case.py")


def run(work, name, args, expected_exit, expected_rows, diagnostic):
    command = [sys.executable, "-B", "-m", "pytest", "-q", "--color=no",
               "--tb=short", "-p", "no:cacheprovider", f"--basetemp=.tmp-{name}", *args]
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": os.environ["PYTHONPATH"],
           "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    result = subprocess.run(command, cwd=work, env=env, capture_output=True,
                            text=True, timeout=15)
    output = result.stdout + result.stderr
    section = re.split(r"^=+ Results =+$", output, flags=re.M)
    rows = []
    if len(section) == 2:
        content = re.split(r"^=+", section[1], maxsplit=1, flags=re.M)[0]
        rows = [line.strip() for line in content.splitlines() if line.startswith("  ")]
    assert (result.returncode, rows) == (expected_exit, expected_rows), (name, output)
    assert diagnostic in output, (name, diagnostic, output)
    return {"name": name, "command": command, "exit": result.returncode,
            "project_summary": rows, "pytest_output": output}


def repair_scratch_hook(work):
    path = work / "tests/conftest.py"
    original = path.read_text()
    guard = "    if not xfailed and not passed:"
    last = '            terminalreporter.line(f"  FAILED     {name}")'
    assert original.count(guard) == original.count(last) == 1
    changed = original.replace(guard, '    errors = terminalreporter.stats.get("error", [])\n'
                               '    if not (xfailed or passed or failed or errors):')
    changed = changed.replace(last, last + '\n    for report in errors:\n'
                              '        name = report.nodeid.split("::")[-1]\n'
                              '        terminalreporter.line(f"  ERROR      {name} ({report.when})")')
    path.write_text(changed)


def main():
    confirmed = "CONFIRMED  local status example"
    passed = "PASSED     test_healthy"
    failed = "FAILED     test_other_failure"
    recovered = ("NOT REPRODUCED  test_resolved: the platform bug may be fixed upstream; "
                 "move it to Resolved Issues and remove its xfail marker")
    setup_error = "ERROR      test_5_sync_http_libraries (setup)"
    with tempfile.TemporaryDirectory(prefix="pytest-report-controls-") as directory:
        work = Path(directory)
        copy_sources(work)
        observations = [
            run(work, "collection", ["--collect-only", "tests/test_examples.py"], 0, [],
                "6 tests collected"),
            run(work, "healthy-and-confirmed", [HEALTHY, CONFIRMED], 0,
                [confirmed, passed], "1 passed, 1 xfailed"),
            run(work, "allowed-reordering", [CONFIRMED, HEALTHY], 0,
                [confirmed, passed], "1 passed, 1 xfailed"),
            run(work, "mixed-failures", [HEALTHY, RESOLVED, OTHER], 1,
                [passed, recovered, failed], "2 failed, 1 passed"),
            run(work, "strict-xpass-alone", [RESOLVED], 1, [], "[XPASS(strict)]"),
            run(work, "fixture-error-with-pass", [HEALTHY, SETUP], 1, [passed],
                "1 passed, 1 error"),
        ]
        repair_scratch_hook(work)
        observations += [
            run(work, "repair-strict-xpass-alone", [RESOLVED], 1, [recovered],
                "[XPASS(strict)]"),
            run(work, "repair-fixture-error-with-pass", [HEALTHY, SETUP], 1,
                [passed, setup_error], "1 passed, 1 error"),
            run(work, "repair-healthy-and-confirmed", [HEALTHY, CONFIRMED], 0,
                [confirmed, passed], "1 passed, 1 xfailed"),
        ]
    print(json.dumps({"python": sys.version, "pytest": pytest.__version__,
                      "requests": requests.__version__, "source_blobs": FILES,
                      "observations": observations}, indent=2))


if __name__ == "__main__":
    main()
