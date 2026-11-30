"""Container entry point. Input contains only one public implementation and suite."""

import base64
import json
import os
from pathlib import Path
import sys
import tempfile

import pytest


class Reports:
    def __init__(self):
        self.calls = {}
        self.errors = []
        self.collected = []

    def pytest_collection_finish(self, session):
        self.collected = [item.nodeid for item in session.items]

    def pytest_collectreport(self, report):
        if report.failed:
            self.errors.append({"phase": "collect", "nodeid": report.nodeid, "detail": report.longreprtext[-1500:]})

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            self.calls[report.nodeid] = {"outcome": report.outcome}
            if report.failed:
                self.calls[report.nodeid]["detail"] = report.longreprtext[-1500:]
        elif report.failed:
            self.errors.append({"phase": report.when, "nodeid": report.nodeid, "detail": report.longreprtext[-1500:]})


def run():
    files = json.load(sys.stdin)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for name, encoded in files.items():
            destination = root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(base64.b64decode(encoded))
        old_cwd = os.getcwd()
        os.chdir(root)
        sys.path.insert(0, str(root))
        reports = Reports()
        stdout, stderr = os.dup(1), os.dup(2)
        try:
            with tempfile.TemporaryFile() as log:
                sys.stdout.flush()
                sys.stderr.flush()
                os.dup2(log.fileno(), 1)
                os.dup2(log.fileno(), 2)
                exit_code = int(pytest.main(["-q", "-p", "no:cacheprovider", "tests"], plugins=[reports]))
                sys.stdout.flush()
                sys.stderr.flush()
                log.seek(0, os.SEEK_END)
                log.seek(max(0, log.tell() - 2500))
                tail = log.read().decode("utf-8", "replace")
        finally:
            os.dup2(stdout, 1)
            os.dup2(stderr, 2)
            os.close(stdout)
            os.close(stderr)
            os.chdir(old_cwd)
        return {
            "pytest_exit": exit_code,
            "collected": reports.collected,
            "calls": reports.calls,
            "errors": reports.errors,
            "output_tail": tail,
            "python": sys.version.split()[0],
            "pytest": pytest.__version__,
        }


if __name__ == "__main__":
    print(json.dumps(run()))
