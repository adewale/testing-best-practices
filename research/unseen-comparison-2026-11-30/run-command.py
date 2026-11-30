"""Record one subject command without inventing model-token or monetary costs."""
import argparse
import datetime
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cwd", default="repo")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    argv = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not argv:
        parser.error("supply the command after --")
    cwd = (ROOT / args.cwd).resolve()
    if not cwd.is_relative_to(ROOT):
        parser.error("command directory must remain inside this packet")
    receipts = ROOT / "command-receipts"
    receipts.mkdir(exist_ok=True)
    run = uuid.uuid4().hex
    output, diagnostic = receipts / (run + ".stdout"), receipts / (run + ".stderr")
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    beginning = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    timed_out = False
    process_exit = None
    start_error = None
    with output.open("xb") as stdout, diagnostic.open("xb") as stderr:
        try:
            process = subprocess.Popen(argv, cwd=cwd, stdout=stdout, stderr=stderr, start_new_session=True,
                                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"})
        except OSError as error:
            start_error = str(error)
            status = 127
        else:
            try:
                status = process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                timed_out = True
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                status = 124
            process_exit = process.returncode
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    record = {"argv": argv, "cwd": str(cwd), "started_at": started,
              "elapsed_seconds": time.monotonic() - beginning,
              "child_cpu_seconds": after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime,
              "exit_code": process_exit, "wrapper_exit_code": status,
              "start_error": start_error, "timed_out": timed_out,
              "stdout": output.relative_to(ROOT).as_posix(), "stderr": diagnostic.relative_to(ROOT).as_posix()}
    (receipts / (run + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    for path, stream in ((output, sys.stdout), (diagnostic, sys.stderr)):
        raw = path.read_bytes()
        stream.write(raw[:24000].decode(errors="replace"))
        if len(raw) > 24000:
            stream.write(f"\n[Output truncated here; full output saved to {path.name}]\n")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
