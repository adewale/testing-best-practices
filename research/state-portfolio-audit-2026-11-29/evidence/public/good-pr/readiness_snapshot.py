"""Replay a HEAD change between the readiness CLI's Git reads in a temporary repo."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


GIT = shutil.which("git")
assert GIT
CLI = Path(sys.argv[1]).resolve() / "skills/good-pr/scripts/check-pr-readiness.py"
ENV = dict(
    os.environ,
    GIT_CONFIG_GLOBAL=os.devnull,
    GIT_CONFIG_NOSYSTEM="1",
    GIT_AUTHOR_DATE="2020-01-01T12:00:00Z",
    GIT_COMMITTER_DATE="2020-01-01T12:00:00Z",
)


def git(repo, *args):
    return subprocess.run(
        [GIT, *args], cwd=repo, env=ENV, check=True, text=True, capture_output=True
    ).stdout.strip()


def check(repo, body, env):
    result = subprocess.run(
        [sys.executable, "-B", str(CLI), "main", str(body), "auto"],
        cwd=repo, env=env, text=True, capture_output=True, check=False,
    )
    if result.stderr:
        raise RuntimeError(result.stderr)
    return {"exit": result.returncode, "stdout": result.stdout.splitlines()}


def has_line(result, text):
    return any(text in line for line in result["stdout"])


with tempfile.TemporaryDirectory() as audit_dir:
    root = Path(audit_dir)
    repo = root / "checkout"
    repo.mkdir()
    git(repo, "init", "--quiet", "-b", "main")
    git(repo, "config", "user.name", "Audit Fixture")
    git(repo, "config", "user.email", "audit@example.org")
    git(repo, "config", "commit.gpgsign", "false")
    (repo / "README.md").write_text("Demo project\n", encoding="utf-8")
    git(repo, "add", "README.md")
    git(repo, "commit", "--quiet", "-m", "Initial revision")
    git(repo, "switch", "--quiet", "-c", "feature")
    (repo / "notes.txt").write_text("One note.\n", encoding="utf-8")
    git(repo, "add", "notes.txt")
    git(repo, "commit", "--quiet", "-m", "Add notes")
    first_head = git(repo, "rev-parse", "HEAD")
    body = root / "pr.md"
    body.write_text("## What\n\nUpdate the demo.\n", encoding="utf-8")
    (repo / "button.css").write_text("button {color: teal}\n", encoding="utf-8")
    git(repo, "add", "button.css")

    first = check(repo, body, ENV)
    bindir = root / "scheduled-git"
    bindir.mkdir()
    wrapper = bindir / "git"
    wrapper.write_text(
        """#!/bin/sh
"$AUDIT_REAL_GIT" "$@" || exit $?
if [ "$1" = diff ] && [ "$3" = --name-only ]; then
    "$AUDIT_REAL_GIT" commit --quiet -m 'Add button styling' || exit $?
fi
""",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    scheduled_env = dict(ENV, AUDIT_REAL_GIT=GIT, PATH=str(bindir) + os.pathsep + ENV["PATH"])
    moving = check(repo, body, scheduled_env)
    second_head = git(repo, "rev-parse", "HEAD")
    second = check(repo, body, ENV)
    files = git(repo, "diff", "main...HEAD", "--name-only").splitlines()

    assert first_head != second_head and files == ["button.css", "notes.txt"]
    assert first["exit"] == 0 and has_line(first, "Diff size: 1") and has_line(first, "Commits: 1")
    assert moving["exit"] == 0 and has_line(moving, "No UI files changed")
    assert has_line(moving, "Diff size: 2") and has_line(moving, "Commits: 2")
    assert has_line(moving, "Visual Evidence Lint (none)")
    assert second["exit"] == 1 and has_line(second, "1 UI-related files changed")
    assert has_line(second, "Visual Evidence Lint (ui)") and has_line(second, "visual-assets")
    print(json.dumps({
        "first_head": first_head, "stable_first": first,
        "commit_after_name_only": moving,
        "second_head": second_head, "second_files": files, "stable_second": second,
    }, indent=2))
