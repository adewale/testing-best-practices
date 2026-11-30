"""Replay two local Pages snapshot CLI invocations. No Wrangler install is required."""

import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time


def wait_for(path):
    deadline = time.monotonic() + 8
    while not path.exists():
        if time.monotonic() >= deadline:
            raise RuntimeError(f"schedule stopped at {path.name}")
        time.sleep(0.01)


def boundary(role, stage, args):
    if role == "git":
        # Forward the real local worktree check, preserving its response.
        git = shutil.which("git", path=os.defpath)
        result = subprocess.run([git, *args])
        slot = os.environ["AUDIT_SLOT"]
        if slot in ("A", "B"):
            (stage / f"checked-{slot}").touch()
            wait_for(stage / ("checked-B" if slot == "A" else "checked-A"))
        return result.returncode

    slot = role.removeprefix("wrangler-")
    if args == ["--version"]:
        print("4.30.0")
    elif args == ["pages", "deployment", "list", "--project-name", "demo", "--json"]:
        if slot == "B":
            wait_for(stage / "A-recorded-deployments")
        rows = json.loads((stage / "fixture.json").read_text())
        rows[0]["Id"] = f"deployment-{slot}"
        response = json.dumps(rows) + "\n"
        (stage / f"response-{slot}.json").write_bytes(response.encode())
        sys.stdout.write(response)
    elif args == ["pages", "secret", "list", "--project-name", "demo"]:
        if slot == "A":
            (stage / "A-recorded-deployments").touch()
            wait_for(stage / "B-published")
        print("FIXTURE_NAME (secret_text)")
    else:
        raise ValueError(f"unexpected fixture command {args}")
    return 0


def start(script, stage, slot, destination):
    argv = [
        sys.executable, str(script), "--kind", "pages", "--name", "demo",
        "--wrangler", str(stage / f"wrangler-{slot}"), "--output-dir",
        str(destination), "--approve-authenticated-read",
    ]
    env = {"PATH": str(stage) + os.pathsep + os.defpath, "AUDIT_SLOT": slot}
    return subprocess.Popen(argv, cwd=stage, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)


def finish(proc):
    out, err = proc.communicate(timeout=16)
    if proc.returncode not in (0, 2):
        raise AssertionError((proc.returncode, out, err))
    return proc.returncode


def observation(destination, fixture_response):
    manifest = json.loads((destination / "manifest.json").read_text())
    cmd = next(row for row in manifest["commands"] if row["label"] == "pages-deployments")
    listed = next(row for row in manifest["files"] if row["path"] == cmd["output"])
    data = (destination / cmd["output"]).read_bytes()
    return {
        "success": manifest["success"],
        "recorded_by": Path(cmd["argv"][0]).name,
        "fixture_sha256": hashlib.sha256(fixture_response.read_bytes()).hexdigest(),
        "command_output_sha256": cmd["output_sha256"],
        "inventory_sha256": listed["sha256"],
        "disk_sha256": hashlib.sha256(data).hexdigest(),
        "deployment_on_disk": json.loads(data)[0]["Id"],
    }


def replay(source):
    script = source / "scripts/capture_wrangler_snapshot.py"
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        stage = Path(tmp)
        shutil.copyfile(source / "evals/fixtures/wrangler-snapshot/pages-deployments.json",
                        stage / "fixture.json")
        for role in ("git", "wrangler-A", "wrangler-B", "wrangler-control"):
            exe = stage / role
            argv = [sys.executable, str(Path(__file__).resolve()), "--boundary", role, tmp]
            exe.write_text("#!/bin/sh\nexec " + shlex.join(argv) + ' "$@"\n')
            exe.chmod(0o700)

        solo = stage / "solo-snapshot"
        assert finish(start(script, stage, "control", solo)) == 0
        control = observation(solo, stage / "response-control.json")
        assert control["success"] and control["deployment_on_disk"] == "deployment-control"
        assert control["fixture_sha256"] == control["command_output_sha256"]
        assert control["command_output_sha256"] == control["inventory_sha256"] == control["disk_sha256"]
        retry = finish(start(script, stage, "control", solo))
        assert retry == 2

        shared = stage / "shared-snapshot"
        first = start(script, stage, "A", shared)
        second = start(script, stage, "B", shared)
        try:
            second_exit = finish(second)
            second_report = observation(shared, stage / "response-B.json")
        finally:
            (stage / "B-published").touch()
            first_exit = finish(first)
        final = observation(shared, stage / "response-A.json")
        assert first_exit == second_exit == 0 and second_report["success"] and final["success"]
        assert second_report["deployment_on_disk"] == "deployment-B"
        assert second_report["fixture_sha256"] == second_report["command_output_sha256"] == second_report["disk_sha256"]
        assert final["recorded_by"] == "wrangler-A" and final["deployment_on_disk"] == "deployment-B"
        assert final["fixture_sha256"] == final["command_output_sha256"]
        assert final["command_output_sha256"] != final["inventory_sha256"] == final["disk_sha256"]
        print(json.dumps({"single": control, "sequential_reuse_exit": retry,
                          "overlap_exit": {"A": first_exit, "B": second_exit},
                          "B_at_completion": second_report, "A_at_completion": final}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--boundary":
        raise SystemExit(boundary(sys.argv[2], Path(sys.argv[3]), sys.argv[4:]))
    default = Path(__file__).resolve().parents[3] / "sources/cfdoctor"
    replay(Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else default)
