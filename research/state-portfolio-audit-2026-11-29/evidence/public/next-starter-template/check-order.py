"""Exercise the pinned npm scripts with a local stand-in for the OpenNext CLI."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


with TemporaryDirectory() as scratch:
    work = Path(scratch)
    shutil.copyfile(Path(sys.argv[1]) / "package.json", work / "package.json")
    cli = work / "node_modules/.bin/opennextjs-cloudflare"
    cli.parent.mkdir(parents=True)
    cli.write_text(
        '#!/bin/sh\nprintf "%s\\n" "$1"\n'
        'if [ "$1" = build ]; then exit "$BUILD_STATUS"; fi\n'
    )
    cli.chmod(0o700)

    for target in ("preview", "deploy"):
        for status in (0, 7):
            result = subprocess.run(
                ["npm", "--offline", "--silent", "run", target],
                cwd=work,
                env={**os.environ, "BUILD_STATUS": str(status), "npm_config_cache": str(work / "cache"),
                     "npm_config_update_notifier": "false"},
                capture_output=True,
                text=True,
                check=False,
            )
            calls = result.stdout.splitlines()
            print(f"{target}, build exit {status}: calls={calls}, npm exit={result.returncode}")
            if calls != (["build", target] if status == 0 else ["build"]) or result.returncode != status:
                raise SystemExit(f"Unexpected calls or exit status. {result.stderr}")
