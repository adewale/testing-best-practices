"""Exercise only npm's routing of the starter's original check script."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


manifest = Path(sys.argv[1]) / "package.json"
cases = [
    # name, next build exit, tsc exit, build warning, expected calls, npm exit
    ("baseline", 0, 0, "", ["next build", "tsc"], 0),
    ("build-fault", 7, 0, "", ["next build"], 7),
    ("typecheck-fault", 0, 2, "", ["next build", "tsc"], 2),
    ("allowed-warning", 0, 0, "warning from successful build", ["next build", "tsc"], 0),
]

with TemporaryDirectory() as scratch:
    work = Path(scratch)
    shutil.copyfile(manifest, work / "package.json")
    bin_dir = work / "node_modules/.bin"
    bin_dir.mkdir(parents=True)
    next_cli = bin_dir / "next"
    next_cli.write_text(
        '#!/bin/sh\nprintf "next %s\\n" "$*" >> "$TRACE"\n'
        'if [ -n "$BUILD_WARNING" ]; then printf "%s\\n" "$BUILD_WARNING" >&2; fi\n'
        'exit "$BUILD_STATUS"\n'
    )
    type_cli = bin_dir / "tsc"
    type_cli.write_text(
        '#!/bin/sh\nprintf "tsc%s\\n" "${*:+ $*}" >> "$TRACE"\nexit "$TYPE_STATUS"\n'
    )
    next_cli.chmod(0o700)
    type_cli.chmod(0o700)

    for name, build_status, type_status, warning, expected_calls, expected_status in cases:
        trace = work / (name + ".txt")
        result = subprocess.run(
            ["npm", "--offline", "--silent", "run", "check"],
            cwd=work,
            env={
                **os.environ,
                "npm_config_cache": str(work / "npm-cache"),
                "npm_config_update_notifier": "false",
                "TRACE": str(trace),
                "BUILD_STATUS": str(build_status),
                "TYPE_STATUS": str(type_status),
                "BUILD_WARNING": warning,
            },
            capture_output=True,
            check=False,
            text=True,
        )
        calls = trace.read_text().splitlines() if trace.exists() else []
        print(f"{name}: calls={calls!r}, npm exit={result.returncode}, stderr={result.stderr.strip()!r}")
        if calls != expected_calls or result.returncode != expected_status:
            raise SystemExit(f"{name} did not dispatch the expected stages or return the expected status")
        if warning and warning not in result.stderr:
            raise SystemExit(f"{name} did not emit its diagnostic")
