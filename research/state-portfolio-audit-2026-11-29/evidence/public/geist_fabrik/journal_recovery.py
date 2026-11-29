"""Exercise the pinned journal writer with real SQLite, files and child processes."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from types import ModuleType

# The pinned cache contains the journal dependency chain. Set just the package
# search path to avoid importing the unrelated ML stack in its __init__.py.
repository = Path(sys.argv[1]).resolve()
package = ModuleType("geistfabrik")
package.__path__ = [str(repository / "src" / "geistfabrik")]
sys.modules[package.__name__] = package

from geistfabrik.journal_writer import JournalWriter
from geistfabrik.models import Suggestion
from geistfabrik.schema import init_db

DATE = datetime(2026, 1, 12)
DATE_NAME = "2026-01-12.md"
FIRST = "First saved suggestion"
NEXT = "Next proposed suggestion"


def suggestion(text):
    return Suggestion(text=text, notes=[], geist_id="demo")


def child(vault, stage, text):
    db = init_db(vault / "state.db")
    writer = JournalWriter(vault, db)
    pause_line = {"after-commit": 531, "before-commit": 528}[stage]

    def stop_at_line(frame, event, arg):
        if (event == "line" and frame.f_code is JournalWriter.write_session.__code__
                and frame.f_lineno == pause_line):
            print("paused", flush=True)
            if sys.stdin.readline().strip() != "resume":
                os._exit(1)
            if stage == "before-commit":
                os._exit(73)
        return stop_at_line

    sys.settrace(stop_at_line)
    writer.write_session(DATE, [suggestion(text)], mode="full", overwrite=True)
    sys.settrace(None)
    db.close()


def start_writer(vault, stage, text):
    worker = subprocess.Popen(
        [sys.executable, "-B", __file__, str(repository), "child", str(vault), stage, text],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    )
    assert worker.stdout.readline().strip() == "paused", worker.poll()
    return worker


def resume(worker, expected_exit):
    worker.communicate("resume\n", timeout=10)
    assert worker.returncode == expected_exit, worker.returncode


def journal_file(vault):
    return vault / "geist journal" / DATE_NAME


def artifacts(vault):
    folder = journal_file(vault).parent
    return sorted(p.suffix for p in folder.iterdir() if p.suffix in {".pending", ".previous"})


def observed_rows(vault):
    db = sqlite3.connect((vault / "state.db").as_uri() + "?mode=ro", uri=True)
    try:
        return db.execute(
            "SELECT suggestion_text, created_at FROM session_suggestions WHERE session_date = ?",
            (DATE.date().isoformat(),),
        ).fetchall()
    finally:
        db.close()


def recover(vault):
    db = init_db(vault / "state.db")
    try:
        JournalWriter(vault, db)
    finally:
        db.close()


def concurrent_cleanup(vault, overlapping):
    first = start_writer(vault, "after-commit", FIRST)
    if not overlapping:
        resume(first, 0)
    second = start_writer(vault, "before-commit", NEXT)
    assert artifacts(vault) == [".pending", ".previous"]
    assert NEXT in journal_file(vault).read_text()
    assert [r[0] for r in observed_rows(vault)] == [FIRST]
    if overlapping:
        resume(first, 0)
    markers_at_crash = artifacts(vault)
    resume(second, 73)
    recover(vault)
    file_text = NEXT if NEXT in journal_file(vault).read_text() else FIRST
    assert file_text in journal_file(vault).read_text()
    database_text = [r[0] for r in observed_rows(vault)]
    assert database_text == [FIRST]
    assert file_text == (NEXT if overlapping else FIRST)
    assert markers_at_crash == ([] if overlapping else [".pending", ".previous"])
    assert artifacts(vault) == []
    return dict(markers_before_child_exit=markers_at_crash,
                recovered_note=file_text, recovered_database=database_text)


def same_rows(vault, repeat_suggestions):
    db = init_db(vault / "state.db")
    path = JournalWriter(vault, db).write_session(DATE, [suggestion(FIRST)])
    db.close()
    old_bytes = path.read_bytes() + b"\nMy handwritten annotation.\n"
    path.write_bytes(old_bytes)
    old_rows = observed_rows(vault)
    assert [row[0] for row in old_rows] == [FIRST]
    new_text = FIRST if repeat_suggestions else NEXT
    worker = start_writer(vault, "before-commit", new_text)
    backup = path.with_name("." + path.name + ".previous")
    assert backup.read_bytes() == old_bytes
    assert b"_Mode: full_" in path.read_bytes()
    assert artifacts(vault) == [".pending", ".previous"]
    resume(worker, 73)
    recover(vault)
    restored_old_file = path.read_bytes() == old_bytes
    assert restored_old_file == (not repeat_suggestions)
    assert (b"handwritten annotation" in path.read_bytes()) == restored_old_file
    assert observed_rows(vault) == old_rows
    assert artifacts(vault) == []
    return dict(restored_annotated_file=restored_old_file,
                previous_rows_including_timestamp_preserved=True, remaining_recovery_files=[])


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "child":
        child(Path(sys.argv[3]), sys.argv[4], sys.argv[5])
    else:
        cases = [
            ("writers_serial_control", concurrent_cleanup, False),
            ("writers_overlap", concurrent_cleanup, True),
            ("changed_rows_control", same_rows, False),
            ("identical_rows", same_rows, True),
        ]
        for label, exercise, value in cases:
            with tempfile.TemporaryDirectory() as tmp:
                print(json.dumps({label: exercise(Path(tmp), value)}))
