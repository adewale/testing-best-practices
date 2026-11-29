"""Run a candidate pytest suite on correct implementations and specified faults."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

IMAGE = "tbp-behavioral-oracles:local"
MAX_REPORT = 1024 * 1024
PYTEST_ARGS = ["-q", "-p", "no:cacheprovider", "--strict-markers"]
TIMEOUT_NOTICE = b"pytest item exceeded the execution deadline\n"

TestId = tuple[str, str]


@dataclass
class TestRun:
    exit_code: int
    outcomes: dict[TestId, str]


class RunnerError(Exception):
    """A test process did not produce usable evidence."""


class TestTimeout(Exception):
    """The supervisor's deadline expired during a pytest item's execution."""


def trusted_sample(candidate: Path, fixture: Path) -> bool:
    if os.environ.get("TBP_TRUSTED_FIXTURE_SELF_TEST") != "1":
        return False
    manifest = json.loads((fixture / "manifest.json").read_text())
    samples = manifest.get("good_samples", [manifest.get("good_sample")])
    samples += manifest.get("bad_samples", [manifest.get("bad_sample")])
    return candidate in {(fixture / name).resolve() for name in samples if name}


def pytest_worker(active: Path, args: list[str]) -> int:
    import pytest

    class ExecutionPhase:
        @pytest.hookimpl(wrapper=True, tryfirst=True)
        def pytest_runtest_protocol(self, item):
            # Fixture setup, test call and teardown all belong to this item.
            active.touch()
            try:
                return (yield)
            finally:
                active.unlink(missing_ok=True)

    sys.path.insert(0, str(Path.cwd()))
    return pytest.main(args, plugins=[ExecutionPhase()])


def supervise_pytest(work: Path, args: list[str], timeout: float) -> tuple[int, bytes]:
    with tempfile.TemporaryDirectory(prefix="tbp-pytest-") as tmp:
        active = Path(tmp) / "active-item"
        report = Path(tmp) / "report.xml"
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-B", __file__, "--pytest", str(active),
                 *args, "--junitxml", str(report)],
                cwd=work,
                env={"PATH": os.defpath, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as exc:
            if active.exists():
                raise TestTimeout(f"pytest item exceeded {timeout:g}s suite deadline") from exc
            raise RunnerError("pytest timed out outside test execution") from exc
        if proc.returncode not in {0, 1, 2, 5}:
            raise RunnerError(f"pytest did not complete normally (exit {proc.returncode})")
        if not report.is_file():
            raise RunnerError(f"pytest produced no report (exit {proc.returncode})")
        with report.open("rb") as stream:
            xml = stream.read(MAX_REPORT + 1)
        if len(xml) > MAX_REPORT:
            raise RunnerError("pytest report exceeded the size limit")
        return proc.returncode, xml


def pytest_report(work: Path, args: list[str], trusted: bool, timeout: float) -> tuple[int, bytes]:
    if trusted:
        return supervise_pytest(work, args, timeout)

    # The in-container supervisor times the pytest child. Container startup
    # and transport have a separate deadline and cannot earn fault credit.
    runner = work.parent / "runner.py"
    shutil.copyfile(__file__, runner)
    runner.chmod(0o644)
    name = "tbp-oracle-" + uuid4().hex
    try:
        proc = subprocess.run(
            [
                "docker",
                "run",
                "--rm",
                "--pull=never",
                "--name",
                name,
                "--network=none",
                "--read-only",
                "--cap-drop=ALL",
                "--security-opt=no-new-privileges",
                "--user=65534:65534",
                "--pids-limit=64",
                "--memory=256m",
                "--cpus=1",
                "--tmpfs=/tmp:rw,noexec,nosuid,size=32m",
                "--workdir=/work",
                "--mount",
                f"type=bind,src={work},dst=/work,readonly",
                "--mount",
                f"type=bind,src={runner},dst=/runner.py,readonly",
                IMAGE,
                "python", "-I", "-B", "/runner.py", "--supervise", str(timeout), *args,
            ],
            capture_output=True,
            timeout=timeout + 30,
        )
    except subprocess.TimeoutExpired as exc:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=10)
        raise RunnerError("Docker exceeded its startup or transport deadline") from exc
    if proc.returncode == 124 and proc.stdout == TIMEOUT_NOTICE:
        raise TestTimeout(f"pytest item exceeded {timeout:g}s suite deadline")
    if len(proc.stdout) > MAX_REPORT:
        raise RunnerError("isolated pytest report exceeded the size limit")
    if not proc.stdout:
        detail = proc.stderr[-500:].decode(errors="replace").strip()
        hint = (
            f"Build {IMAGE} with Dockerfile.behavioral-oracles. "
            if proc.returncode == 125
            else ""
        )
        raise RunnerError(
            f"isolated pytest produced no report (exit {proc.returncode}). {hint}{detail}"
        )
    return proc.returncode, proc.stdout


def run_tests(candidate: Path, modules: dict[str, str], trusted: bool, timeout: float) -> TestRun:
    with tempfile.TemporaryDirectory(prefix="tbp-behavior-") as tmp:
        work = Path(tmp) / "work"
        work.mkdir()
        work.chmod(0o755)
        for source in candidate.rglob("*.py"):
            if source.is_symlink() or not source.is_file():
                raise ValueError(
                    f"candidate Python source must be a regular file: {source.name}"
                )
            relative = source.relative_to(candidate)
            if relative.as_posix() in modules:
                raise ValueError(
                    f"candidate replaces fixture implementation: {relative}"
                )
            target = work / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        for name, contents in modules.items():
            target = work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(contents)
        for path in work.rglob("*"):
            path.chmod(0o755 if path.is_dir() else 0o644)
        args = list(PYTEST_ARGS)
        if "_tbp_fixture.py" in modules:
            args += ["-p", "_tbp_fixture"]
        code, xml = pytest_report(work, args, trusted, timeout)

    report = ET.fromstring(xml)
    if report.tag not in {"testsuite", "testsuites"} or (
        report.tag == "testsuites" and report.find("testsuite") is None
    ):
        raise RunnerError("pytest returned XML without a test suite")
    outcomes = {}
    for case in report.findall(".//testcase"):
        test_id = (case.get("classname", ""), case.get("name", ""))
        if test_id in outcomes:
            raise ValueError(f"duplicate reported test ID: {test_id}")
        outcomes[test_id] = next(
            (
                status
                for status in ("error", "skipped", "failure")
                if case.find(status) is not None
            ),
            "pass",
        )
    if code == 2 and "error" not in outcomes.values():
        raise RunnerError("pytest was interrupted without a reported collection error")
    return TestRun(code, outcomes)


def grade(
    fixture: Path,
    baseline: dict[str, str],
    faults: dict[str, dict[str, str]],
    *,
    equivalents: dict[str, dict[str, str]] | None = None,
    timeout: float = 30,
) -> int:
    candidate = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()).resolve()
    try:
        if not candidate.is_dir():
            raise ValueError("candidate directory does not exist")
        trusted = trusted_sample(candidate, fixture)
        correct = [("reference", baseline)]
        for label, changes in (equivalents or {}).items():
            correct.append((label, {**baseline, **changes}))

        expected_ids = None
        for label, implementation in correct:
            try:
                result = run_tests(candidate, implementation, trusted, timeout)
            except TestTimeout as exc:
                raise ValueError(f"{label}: {exc}") from exc
            if result.exit_code or set(result.outcomes.values()) != {"pass"}:
                raise ValueError(
                    f"{label} requires passing, non-skipped tests (pytest exit {result.exit_code}): {result.outcomes}"
                )
            if expected_ids is not None and result.outcomes.keys() != expected_ids:
                raise ValueError(f"{label}: test collection changed")
            expected_ids = result.outcomes.keys()

        for label, changes in faults.items():
            modified = {**baseline, **changes}
            if any(modified == implementation for _, implementation in correct):
                raise RunnerError(
                    f"fixture fault {label!r} is identical to a correct implementation"
                )
            try:
                result = run_tests(candidate, modified, trusted, timeout)
            except TestTimeout as exc:
                print(f"{label}: detected by test timeout ({exc})")
                continue
            if result.outcomes.keys() != expected_ids or set(
                result.outcomes.values()
            ) & {"skipped", "error"}:
                raise ValueError(
                    f"{label}: test collection changed, skipped, or errored"
                )
            failed = [
                test_id
                for test_id, status in result.outcomes.items()
                if status == "failure"
            ]
            if result.exit_code != 1 or not failed:
                raise ValueError(
                    f"{label}: broken behavior survived the candidate tests (pytest exit {result.exit_code})"
                )
            names = ", ".join(f"{module}.{test}" for module, test in failed)
            print(f"{label}: failed tests: {names}")
    except (RunnerError, OSError, subprocess.SubprocessError, ET.ParseError) as exc:
        print(f"grading unavailable: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "--pytest":
        raise SystemExit(pytest_worker(Path(sys.argv[2]), sys.argv[3:]))
    if sys.argv[1] == "--supervise":
        try:
            status, xml = supervise_pytest(Path.cwd(), sys.argv[3:], float(sys.argv[2]))
        except TestTimeout:
            sys.stdout.buffer.write(TIMEOUT_NOTICE)
            raise SystemExit(124)
        except (OSError, RunnerError) as error:
            raise SystemExit(str(error))
        sys.stdout.buffer.write(xml)
        raise SystemExit(status)
    raise SystemExit("expected --supervise or --pytest")
