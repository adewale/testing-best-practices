"""Run the repository's selected pytest tests and a synthetic Click comparison."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


SCRIPT = Path(__file__).resolve()
SOURCE = SCRIPT.parents[3] / "sources" / "claude-history-explorer"
DEPS = Path("/tmp/che-audit-run-1yotd7ir/deps")
NATIVE = {
    "sessions": [
        "TestSessionsCommand",
        "TestCriticalErrorPaths::test_sessions_position_display_head",
        "TestCriticalErrorPaths::test_sessions_position_display_tail",
    ],
    "show": ["TestShowCommand"],
}
CLI_BLOB = "1d9e48bf17ac72546bd7291b9ea636f03400fcc9"
TEST_BLOB = "c1700972d9b6131f1cb4eb93baaae27c7d346bdf"


def blob(path):
    value = path.read_bytes()
    return hashlib.sha1(f"blob {len(value)}\0".encode() + value).hexdigest()


def prepare(source, trial, variant):
    package = trial / "claude_history_explorer"
    package.mkdir(parents=True)
    for path in (source / package.name).glob("*.py"):
        shutil.copyfile(path, package / path.name)
    tests = trial / "tests"
    tests.mkdir()
    for name in ("conftest.py", "test_cli_integration.py"):
        shutil.copyfile(source / "tests" / name, tests / name)
    assert blob(tests / "test_cli_integration.py") == TEST_BLOB
    cli = package / "cli.py"
    assert blob(cli) == CLI_BLOB
    if variant == "pinned":
        return
    code = cli.read_text()
    for data in ("project.session_files", "session.messages"):
        expression = f"{data}[-limit:] if tail else {data}[:limit]"
        assert code.count(expression) == 1
        if variant == "always-head":
            replacement = f"{data}[:limit]"
        elif variant == "zero-repair":
            replacement = f"{data}[-limit:] if tail and limit != 0 else {data}[:limit]"
        else:
            raise ValueError(variant)
        code = code.replace(expression, replacement)
    cli.write_text(code)


def write_project(projects, alternate):
    directory = projects / "-synthetic-orchard"
    directory.mkdir(parents=True)
    sessions = [("idold", 1), ("idnew", 3), ("idmid", 2)]
    if alternate:
        sessions.reverse()
    for stem, day in sessions:
        path = directory / (stem + ".jsonl")
        records = []
        for position, content in enumerate(("alpha", "bravo", "charlie")):
            body = content if not alternate else [{"type": "text", "text": content}]
            row = {
                "type": "user",
                "timestamp": f"2025-01-{day:02d}T10:0{position}:00Z",
                "message": {"content": body},
            }
            records.append(json.dumps(row, sort_keys=alternate))
        path.write_text("\n".join(records) + "\n", encoding="utf-8")
        # File modifications and message dates agree on oldest, middle, and newest.
        modified = 1735689600 + (day - 1) * 86400 + 12 * 3600
        os.utime(path, (modified, modified))


def probe(case):
    from click.testing import CliRunner
    from claude_history_explorer import cli, projects

    assert Path(cli.__file__).resolve() == Path.cwd() / "claude_history_explorer" / "cli.py"
    runner = CliRunner()
    alternate = case == "allowed"
    flag = "-t" if alternate else "--tail"
    head = ["--head"] if alternate or case == "zero" else []
    limit = "0" if case == "zero" else "1"
    commands = [
        (["sessions", "orchard", "-n", limit, *head], ["idnew"]),
        (["sessions", "orchard", "-n", limit, flag], ["idold"]),
        (["show", "idnew", "--raw", "-n", limit, *head], ["alpha"]),
        (["show", "idnew", "--raw", "-n", limit, flag], ["charlie"]),
    ]
    failures = []
    with TemporaryDirectory() as fixture:
        project_root = Path(fixture) / "projects"
        write_project(project_root, alternate)
        # Substitute only the lookup root. Discovery, parsing, slicing, and rendering are real.
        with patch.object(projects, "get_projects_dir", return_value=project_root):
            for args, expected in commands:
                if case == "zero":
                    expected = []
                result = runner.invoke(cli.main, args, terminal_width=140, color=False)
                if result.exit_code != 0:
                    raise RuntimeError(f"{args}: {result.exception}")
                if args[0] == "sessions":
                    actual = re.findall(r"\b(?:idnew|idmid|idold)\b", result.output)
                    footer = next((v.strip() for v in result.output.splitlines()
                                   if "Showing " in v), "")
                else:
                    actual = []
                    raw = result.output.strip()
                    while raw:
                        obj, consumed = json.JSONDecoder().raw_decode(raw)
                        actual.append(obj["content"])
                        raw = raw[consumed:].lstrip()
                    footer = ""
                same = actual == expected
                print(json.dumps({"args": args, "cli_exit": result.exit_code, "expected": expected,
                                  "actual": actual, "matches": same, "footer": footer}))
                if not same:
                    failures.append(args)
    return int(bool(failures))


def run(args):
    if args.probe:
        return probe(args.probe)
    outcomes = []
    with TemporaryDirectory(prefix="claude-history-window-") as work:
        for variant in ("pinned", "always-head", "zero-repair"):
            trial = Path(work) / variant
            prepare(args.source, trial, variant)
            deps = trial / "deps"
            shutil.copytree(args.deps, deps, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "bin"))
            env = dict(os.environ, PYTHONPATH=os.pathsep.join((str(trial), str(deps))),
                       PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONDONTWRITEBYTECODE="1",
                       COLUMNS="140", NO_COLOR="1")
            executions = []
            for suite, ids in NATIVE.items():
                nodes = ["tests/test_cli_integration.py::" + v for v in ids]
                executions.append((suite, ["-m", "pytest", "-p", "no:cacheprovider", "-q", "--tb=short", *nodes]))
            for case in ("positive", "allowed", "zero"):
                if case == "allowed" and variant != "pinned":
                    continue
                executions.append((case, [str(SCRIPT), "--probe", case]))
            for name, argv in executions:
                command = [sys.executable, "-B", *argv]
                print(f"\n{variant} / {name} in scratch trial\n$ {' '.join(command)}", flush=True)
                done = subprocess.run(command, cwd=trial, env=env, timeout=30)
                print(f"exit={done.returncode}", flush=True)
                outcomes.append((variant, name, done.returncode))
    expected_failures = {("pinned", "zero"), ("always-head", "show"), ("always-head", "positive")}
    print("\nObserved process outcomes", json.dumps(outcomes))
    return int(any(code != int((variant, case) in expected_failures) for variant, case, code in outcomes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--deps", type=Path, default=DEPS)
    parser.add_argument("--probe", choices=("positive", "allowed", "zero"))
    sys.exit(run(parser.parse_args()))
