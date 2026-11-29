"""Replay two local observations against a supplied checkout of the pinned skill."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace


REVISION = "4248d3ca8de186b010b8638264bd0b6aa4a08aa6"
SKILL = Path("skills/python-workers/SKILL.md")
PATTERNS = SKILL.parent / "references/python-workers/patterns.md"
CHECK = Path("scripts/check_last_verified.py")
BLOBS = {
    SKILL: "65a9ac84a69075c0b59e1c3aefb8494acb62b055",
    PATTERNS: "2125e89b38862fa78a368d3c7c9913d7e3fd5214",
    CHECK: "7faadbbd9d1ee8ef5f2c26d54c836d6d0af52de2",
}


def check_source(root):
    for path, want in BLOBS.items():
        data = (root / path).read_bytes()
        got = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if got != want:
            raise ValueError(f"{path} differs from {REVISION}")


def run_freshness(src, root):
    def git(*args, when=None, ok=True):
        env = os.environ.copy()
        if when:
            env.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
        return subprocess.run(
            ["git", *args], cwd=root, env=env, capture_output=True, text=True, check=ok
        )

    def commit(label, when):
        git("add", ".")
        git("commit", "-qm", label, when=when)

    def check(label):
        result = subprocess.run(
            [sys.executable, "-B", CHECK], cwd=root, capture_output=True, text=True
        )
        return {
            "case": label,
            "guide": guide.read_text().strip(),
            "guide_blob": git("hash-object", str(guide)).stdout.strip(),
            "exit": result.returncode,
            "verdict": (result.stdout + result.stderr).strip(),
        }

    (root / CHECK.parent).mkdir(parents=True)
    (root / SKILL.parent).mkdir(parents=True)
    shutil.copyfile(src / CHECK, root / CHECK)
    shutil.copyfile(src / SKILL, root / SKILL)
    guide = root / SKILL.parent / "guide.md"
    guide.write_text("Use a one-minute interval.\n")
    git("init", "-q", "-b", "main")
    git("config", "user.name", "Local fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    commit("Original skill content", "2026-10-05T08:00:00Z")

    skill_file = root / SKILL
    text = skill_file.read_text().replace("last_verified: 2026-02-08", "last_verified: 2026-10-06")
    skill_file.write_text(text.replace("verification_status: stale", "verification_status: verified"))
    commit("Record review of original content", "2026-10-06T09:00:00Z")
    reviewed = git("rev-parse", "HEAD").stdout.strip()
    results = [check("reviewed content")]

    guide.write_text("Use a five-minute interval.\n")
    commit("Change the guide after the review", "2026-10-06T16:00:00Z")
    results.append(check("subsequent same-day content edit"))
    guide.write_text("Use a ten-minute interval.\n")
    commit("Change the guide the next day", "2026-10-07T09:00:00Z")
    results.append(check("subsequent next-day content edit"))
    skill_file.write_text(skill_file.read_text().replace("verification_status: verified", "verification_status: stale"))
    commit("Declare the outstanding review", "2026-10-07T09:05:00Z")
    results.append(check("explicitly stale"))

    # The two parents change the guide before a review. The final conflict
    # resolution supplies a third value after that review.
    git("checkout", "-qb", "first", reviewed)
    guide.write_text("Use a three-minute interval.\n")
    commit("First guide edit", "2026-10-07T08:00:00Z")
    git("checkout", "-qb", "second", reviewed)
    guide.write_text("Use a four-minute interval.\n")
    commit("Second guide edit", "2026-10-07T08:10:00Z")
    skill_file.write_text(skill_file.read_text().replace("last_verified: 2026-10-06", "last_verified: 2026-10-08"))
    commit("Record review of four-minute advice", "2026-10-08T09:00:00Z")
    results.append(check("review of second branch before merging"))
    merge = git("merge", "--no-ff", "--no-commit", "first", ok=False)
    assert merge.returncode == 1 and "CONFLICT (content)" in merge.stdout, merge
    guide.write_text("Use a seven-minute interval.\n")
    commit("Resolve the guide conflict with a third interval", "2026-10-09T12:00:00Z")
    merged = check("new content introduced by next-day merge resolution")
    merged["committed_on"] = git("show", "-s", "--format=%cI", "HEAD").stdout.strip()
    merged["parent_guides"] = [
        git("show", f"HEAD^{n}:{guide.relative_to(root)}").stdout.strip() for n in (1, 2)
    ]
    results.append(merged)
    assert [x["exit"] for x in results] == [0, 0, 1, 0, 0, 0], results
    assert results[0]["guide_blob"] != results[1]["guide_blob"]
    assert merged["guide"] not in merged["parent_guides"]
    return results


def run_queue(src):
    doc = src / PATTERNS
    lines = doc.read_text().splitlines(keepends=True)

    class PermanentError(Exception):
        pass

    ns = {"WorkerEntrypoint": object, "PermanentError": PermanentError, "HAS_PYODIDE": False}
    for heading in ("### Python-to-JS helper", "### Mock Queue", "## Queue Message Handling"):
        start = lines.index("```python\n", lines.index(heading + "\n")) + 1
        end = lines.index("```\n", start)
        exec(compile("\n" * start + "".join(lines[start:end]), str(doc), "exec"), ns)

    async def batch(kinds):
        queue = ns["MockQueue"]()
        worker = ns["Default"]()
        worker.env = SimpleNamespace(DEAD_LETTER_QUEUE=queue)
        processed = []
        effects = []

        async def process(job):
            kind = job["kind"]
            processed.append(kind)
            if kind == "permanent":
                raise PermanentError("job cannot be processed")
            if kind == "transient":
                raise TimeoutError("try later")

        worker.process = process
        messages = [
            SimpleNamespace(
                body=SimpleNamespace(to_py=lambda k=k: {"kind": k}),
                ack=lambda k=k: effects.append([k, "ack"]),
                retry=lambda k=k: effects.append([k, "retry"]),
            )
            for k in kinds
        ]
        error = None
        try:
            await worker.queue(SimpleNamespace(messages=messages))
        except NameError as exc:
            error = f"{type(exc).__name__}: {exc}"
        return dict(batch=kinds, processed=processed, effects=effects, sent=queue.messages, error=error)

    controls = asyncio.run(batch(["good", "transient", "tail"]))
    actual = asyncio.run(batch(["permanent", "tail"]))
    assert controls["processed"] == controls["batch"] and controls["error"] is None
    assert controls["effects"] == [["good", "ack"], ["transient", "retry"], ["tail", "ack"]]
    assert actual["processed"] == ["permanent"] and actual["sent"] == [] and actual["effects"] == []
    assert actual["error"] == "NameError: name 'e' is not defined", actual
    return [controls, actual]


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    check_source(root)
    with tempfile.TemporaryDirectory() as scratch:
        observed = run_freshness(root, Path(scratch))
    print(json.dumps({"revision": REVISION, "freshness": observed, "queue_example": run_queue(root)}, indent=2))
