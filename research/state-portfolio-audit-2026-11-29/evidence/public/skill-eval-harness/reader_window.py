"""Schedule a real reader between the two publication renames, then let the writer succeed."""

import json
from multiprocessing import get_context
import os
from pathlib import Path
import sys
import tempfile

import witness


def writer(work, slot, staged, start, between, finish):
    real_replace = os.replace

    def scheduled_replace(src, dst):
        if Path(src) == slot and Path(dst).name.startswith(f".{slot.name}.artifact-backup-"):
            staged.set()
            if not start.wait(30):
                raise TimeoutError("no permission to execute first rename")
            real_replace(src, dst)
            between.set()
            if not finish.wait(30):
                raise TimeoutError("no permission to execute second rename")
            return
        real_replace(src, dst)

    os.replace = scheduled_replace
    sys.argv = ["skill-benchmark", *map(str, witness.runner_args(work))]
    raise SystemExit(witness.sb.main())


def observe_reader(work):
    observation = witness.observe(work)[witness.VARIANT]
    return {key: observation[key] for key in ("missing_output", "execution_valid", "artifact_state", "junit_failure")}


def run(trace_path, outside_only):
    ctx = get_context("fork")
    with tempfile.TemporaryDirectory(prefix="publication-window-") as temp:
        work = Path(temp)
        witness.cli("prepare", witness.MANIFEST, "--split", "tune", "--out", work / "tasks.jsonl")
        witness.cli(*witness.runner_args(work))
        slot = next(p.parent for p in (work / "runs" / witness.CASE / witness.VARIANT).rglob("trace.jsonl"))
        old_inode = slot.stat().st_ino
        start, staged, between, finish = [ctx.Event() for _ in range(4)]
        proc = ctx.Process(target=writer, args=(work, slot, staged, start, between, finish))
        proc.start()
        steps = []
        seen = "unread"

        def generation():
            if not slot.exists():
                return "missing"
            return "old" if slot.stat().st_ino == old_inode else "new"

        def capture(action, stage):
            state = {"writer": stage, "published": generation(), "seen": seen}
            steps.append({"action": action, "state": state} if action else {"state": state})

        try:
            assert staged.wait(20)
            assert witness.sb.artifact_commit_valid(slot)
            staged_dirs = list(slot.parent.glob(f".{slot.name}.artifact-stage-*"))
            assert len(staged_dirs) == 1 and witness.sb.artifact_commit_valid(staged_dirs[0])
            capture(None, "staged")
            initial = observe_reader(work)
            assert not initial["missing_output"] and initial["junit_failure"] is None
            seen = generation()
            capture("Read", "staged")
            start.set()
            assert between.wait(20)
            in_gap = None
            if not outside_only:
                capture("Backup", "between")
                in_gap = observe_reader(work)
                assert in_gap["missing_output"] and in_gap["junit_failure"].startswith("missing output")
                seen = "missing" if in_gap["missing_output"] else generation()
                capture("Read", "between")
        finally:
            start.set()
            finish.set()
            proc.join(30)
            if proc.is_alive():
                proc.terminate()
                proc.join(5)
        assert proc.exitcode == 0, proc.exitcode
        capture("Install", "done")
        final = observe_reader(work)
        assert not final["missing_output"] and final["junit_failure"] is None
        assert generation() == "new" and witness.sb.artifact_commit_valid(slot)
        seen = generation()
        capture("Read", "done")
        if trace_path:
            trace_path.write_text("".join(json.dumps(step) + "\n" for step in steps))
        print(json.dumps({"writer_exit": proc.exitcode, "reader_before": initial, "reader_between": in_gap, "reader_after": final}, indent=2))


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else None, "--outside-only" in sys.argv[2:])
