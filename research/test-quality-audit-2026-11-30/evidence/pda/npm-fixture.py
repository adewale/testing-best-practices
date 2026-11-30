#!/usr/bin/env python3
"""Stand in for the registry, installs and typechecking; delegate pkg set to real npm."""
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

args = sys.argv[1:]
mode = os.environ["PDA_AUDIT_MODE"]
pi = "@earendil-works/pi-ai"
manifest = Path("package.json")


def record(**values):
    with open(os.environ["PDA_AUDIT_EVENTS"], "a") as events:
        print(json.dumps(values), file=events)


if args[0] == "view":
    package, field = args[1:3]
    data = {
        (pi, "versions"): ["1.6.1", "1.7.0"],
        ("agents", "versions"): ["0.34.1", "0.35.0"],
        ("agents@0.34.1", "peerDependencies"): {pi: "~1.6.1"},
        ("agents@0.35.0", "peerDependencies"): {pi: "^0.7.2" if mode.startswith("caret") else "~1.7.0"},
        (pi, "time"): {"1.6.1": "2026-11-25T00:00:00Z"},
    }
    # The production CLI deliberately skips fetching for a non-GitHub repository.
    print(json.dumps({} if field == "repository" else data[package, field]))
elif args[:2] == ["pkg", "set"]:
    paths = [manifest, Path.cwd()]
    original = [(p, stat.S_IMODE(p.stat().st_mode)) for p in paths]
    try:
        if mode in {"read-only", "repaired"}:
            for p, permissions in original:
                p.chmod(permissions & ~0o222)
        result = subprocess.run([os.environ["PDA_AUDIT_NPM"], *args], capture_output=True, text=True)
    finally:
        for p, permissions in original:
            p.chmod(permissions)
    diagnostic = next((line for line in result.stderr.splitlines() if "code EACCES" in line), "")
    record(step="real npm pkg set", exit=result.returncode, permission_denied="EACCES" in result.stderr, diagnostic=diagnostic)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    sys.exit(result.returncode)
elif args[0] == "install" or args[:2] == ["run", "typecheck"]:
    dependencies = json.loads(manifest.read_text())["dependencies"]
    record(step="stub " + " ".join(args[:2]), pi=dependencies[pi], agents=dependencies["agents"])
else:
    sys.exit("unrecognized npm fixture invocation " + repr(args))
