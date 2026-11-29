"""Run Wrapped against synthetic JSONL files from a pinned checkout."""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def record(timestamp, role, content):
    return json.dumps({
        "type": role,
        "timestamp": timestamp,
        "message": {"role": role, "content": content},
    }) + "\n"


def set_mtime(path, timestamp):
    seconds = datetime.fromisoformat(timestamp).timestamp()
    os.utime(path, (seconds, seconds))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Pinned repository checkout")
    parser.add_argument("--traces", type=Path, help="Output directory for recorded traces")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    source = args.source.resolve()
    sys.path.insert(0, str(source))

    from click.testing import CliRunner
    from claude_history_explorer import projects, wrapped
    from claude_history_explorer.cli import main as cli

    assert Path(wrapped.__file__).resolve() == source / "claude_history_explorer/wrapped.py"
    runner = CliRunner()

    def run_wrapped(root):
        with patch.object(projects, "get_projects_dir", return_value=root):
            run = runner.invoke(cli, ["wrapped", "--year", "2025", "--raw"])
        if run.exit_code:
            raise RuntimeError(run.output) from run.exception
        return json.loads(run.output)

    with TemporaryDirectory(prefix="wrapped-calendar-") as scratch:
        root = Path(scratch)
        project = root / "-fixture-calendar"
        project.mkdir()
        early = project / "earlier.jsonl"
        late = project / "later.jsonl"
        jan2 = "2025-01-02T12:00:00+00:00"
        jan4 = "2025-01-04T12:00:00+00:00"
        early.write_text(record(jan2, "user", "Plan"), encoding="utf-8")
        late.write_text(record(jan4, "user", "Review"), encoding="utf-8")
        set_mtime(early, jan2)
        set_mtime(late, jan4)

        def timeline():
            report = run_wrapped(root)
            dates = [row[0] for row in report["te"] if row[1] == 3 and row[3] == 0]
            return {"messages": report["m"], "sessions": report["s"], "new_project_days": dates}

        recent_first = timeline()
        set_mtime(early, "2025-01-05T12:00:00+00:00")
        older_first = timeline()
        print(json.dumps({"later_session_has_newer_mtime": recent_first, "earlier_session_has_newer_mtime": older_first}))
        assert recent_first == {"messages": 2, "sessions": 2, "new_project_days": [4]}
        assert older_first == {"messages": 2, "sessions": 2, "new_project_days": [2]}

    # For these fixtures there are no tools, long messages, or error terms.
    # A single message has the all-zero shape. With two messages, the first
    # and third of four message-index buckets each contain one message.
    shapes = {1: [0] * 8, 2: [100, 0, 100, 0, 0, 0, 0, 0]}
    with TemporaryDirectory(prefix="wrapped-fingerprint-") as scratch:
        root = Path(scratch)
        project = root / "-fixture-append"
        project.mkdir()
        log = project / "notes.jsonl"
        log.write_text(record("2025-01-02T12:00:00Z", "user", "Plan"), encoding="utf-8")
        real_parse = wrapped.parse_session

        def observe(append):
            initial_rows = len(log.read_text(encoding="utf-8").splitlines())
            steps = [{"state": f"disk-{initial_rows}", "facts": {"phase": "ready", "disk_rows": initial_rows}}]
            reads = []

            def recorded_parse(path, project_path):
                session = real_parse(path, project_path)
                reads.append(session.message_count)
                if len(reads) == 1:
                    steps.append({"state": f"read-{reads[0]}", "action": "parse", "facts": {"phase": "read", "observed_rows": reads[0]}})
                    if append:
                        with log.open("a", encoding="utf-8") as stream:
                            stream.write(record("2025-01-02T12:01:00Z", "assistant", "Ready"))
                        rows = len(log.read_text(encoding="utf-8").splitlines())
                        steps.append({"state": "appended", "action": "append", "facts": {"phase": "appended", "disk_rows": rows}})
                return session

            with patch.object(wrapped, "parse_session", new=recorded_parse):
                report = run_wrapped(root)
            [row] = report["sf"]
            count, shape = row[1], row[6:]
            facts = {"phase": "published", "row_messages": count, "shape": shape, "fixture_shape_for_count": shapes[count]}
            steps.append({"state": f"published-{count}", "action": "publish", "facts": facts})
            observed = {"parse_counts": reads, "report_messages": report["m"], "row_messages": count, "shape": shape}
            return observed, {"source": "Real JSONL parse returns and wrapped --raw JSON, synthetic session notes.jsonl", "steps": steps}

        before, before_trace = observe(append=False)
        during, during_trace = observe(append=True)
        after, after_trace = observe(append=False)
        print(json.dumps({"before_append": before, "append_between_reads": during, "after_append": after}))
        assert before == {"parse_counts": [1, 1], "report_messages": 1, "row_messages": 1, "shape": shapes[1]}
        assert during == {"parse_counts": [1, 2], "report_messages": 1, "row_messages": 1, "shape": shapes[2]}
        assert after == {"parse_counts": [2, 2], "report_messages": 2, "row_messages": 2, "shape": shapes[2]}
        if args.traces:
            for name, trace in [("before", before_trace), ("during", during_trace), ("after", after_trace)]:
                write_json(args.traces / f"{name}.json", trace)


if __name__ == "__main__":
    main()
