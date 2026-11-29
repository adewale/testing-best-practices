"""Run the pinned pytest verdict and terminal-summary code on fixed observations."""

import hashlib
import importlib.util
import io
import json
import os
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


def forbid_external_io(event, args):
    if event.startswith("socket.") or event in {"subprocess.Popen", "os.system"}:
        raise RuntimeError(f"External I/O disabled in this witness: {event}")


def verify_blob(path, expected):
    data = path.read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == expected


GOOD_HEADERS = {"User-Agent": "repro/1.0", "X-Custom": "preserved"}
SETUP_CASE = "test_4b_memory_crash_probe"
ACTIVE_HEADER_CASE = "test_3_httpx_headers"
PASSING_HEADER_CASE = "test_5_sync_http_libraries"


class Boundary:
    def __init__(self):
        self.setup_status = None
        self.calls = []

    @pytest.fixture
    def deployed_url(self):
        return "audit://no-transport"

    @pytest.fixture
    def dev_server(self, request):
        return {ACTIVE_HEADER_CASE: 3, PASSING_HEADER_CASE: 5}[request.node.name]

    @pytest.fixture
    def header_echo_server(self):
        return {"received": [GOOD_HEADERS.copy(), GOOD_HEADERS.copy()]}

    def post(self, *args, **kwargs):
        assert self.setup_status in (429, 503) and not self.calls
        self.calls.append("setup")
        return SimpleNamespace(status_code=self.setup_status)

    def get(self, url, *args, **kwargs):
        assert self.setup_status is None, "No later check is allowed after setup failure"
        self.calls.append("header observation")
        if url == "http://localhost:3/test":
            body = {"jsfetch_received": GOOD_HEADERS, "httpx_received": GOOD_HEADERS}
        elif url == "http://localhost:5/test":
            result = {"status_code": 200, "received": GOOD_HEADERS}
            body = {
                "headers_sent": GOOD_HEADERS,
                "results": {"requests": result, "urllib3": result},
            }
        else:
            raise AssertionError("Unexpected fixture input")
        return SimpleNamespace(status_code=200, json=lambda: body)


def run_case(examples, summary, boundary, selected, setup_status=None):
    boundary.setup_status = setup_status
    boundary.calls = []
    output = io.StringIO()
    args = ["-q", "-c", os.devnull, "--noconftest", "-p", "no:cacheprovider"]
    args.extend(f"{examples}::{name}" for name in selected)
    with redirect_stdout(output), redirect_stderr(output):
        status = pytest.main(args, plugins=[summary, boundary])
    lines = output.getvalue().splitlines()
    return {
        "setup_status": setup_status,
        "calls": boundary.calls.copy(),
        "pytest_exit": int(status),
        "pytest_xfailed": any("1 xfailed" in line for line in lines),
        "pytest_strict_xpass": any("[XPASS(strict)]" in line for line in lines),
        "ordinary_setup_assertion": any(
            "AssertionError: Seed failed" in line and "HTTP 429" in line for line in lines
        ),
        "confirmed_line": any(line.strip().startswith("CONFIRMED  ") for line in lines),
        "not_reproduced_line": any(line.strip().startswith("NOT REPRODUCED  ") for line in lines),
        "passed_line": any(line.strip().startswith("PASSED  ") for line in lines),
    }


def main(repo):
    sys.dont_write_bytecode = True
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    os.environ.pop("PYTEST_ADDOPTS", None)
    os.environ.pop("PYTEST_PLUGINS", None)
    sys.addaudithook(forbid_external_io)
    conftest = repo / "tests/conftest.py"
    examples = repo / "tests/test_examples.py"
    verify_blob(conftest, "233ec9b90d6033c1788ab9b0f68f90ba3a353bf9")
    verify_blob(examples, "c1af7192db4ebc214fe937e5e599f6604c867b60")

    spec = importlib.util.spec_from_file_location("checked_in_conftest", conftest)
    checked_in = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checked_in)
    summary = ModuleType("checked_in_summary_only")
    summary.pytest_terminal_summary = checked_in.pytest_terminal_summary
    boundary = Boundary()
    fake_requests = ModuleType("requests")
    fake_requests.get = boundary.get
    fake_requests.post = boundary.post
    sys.modules["requests"] = fake_requests

    outage = run_case(examples, summary, boundary, [SETUP_CASE], 503)
    rejected = run_case(examples, summary, boundary, [SETUP_CASE], 429)
    alone = run_case(examples, summary, boundary, [ACTIVE_HEADER_CASE])
    together = run_case(examples, summary, boundary, [ACTIVE_HEADER_CASE, PASSING_HEADER_CASE])
    observations = {
        "setup_unavailable": outage,
        "setup_rejected": rejected,
        "active_alone": alone,
        "active_and_passing_control": together,
    }
    print(json.dumps({
        "python": sys.version.split()[0],
        "pytest": pytest.__version__,
        "observations": observations,
    }, indent=2))
    assert outage["calls"] == rejected["calls"] == ["setup"]
    assert outage["pytest_exit"] == 0 and outage["pytest_xfailed"] and outage["confirmed_line"]
    assert rejected["pytest_exit"] == 1 and rejected["ordinary_setup_assertion"]
    assert not rejected["pytest_xfailed"] and not rejected["confirmed_line"]
    assert alone["calls"] == ["header observation"] and together["calls"] == alone["calls"] * 2
    assert alone["pytest_strict_xpass"] and together["pytest_strict_xpass"]
    assert alone["pytest_exit"] == together["pytest_exit"] == 1
    assert not alone["not_reproduced_line"]
    assert together["not_reproduced_line"] and together["passed_line"]


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
