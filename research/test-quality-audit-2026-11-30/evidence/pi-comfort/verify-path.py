"""Replay the bounded output-path checks using scratch copies of the pinned files."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


parser = argparse.ArgumentParser()
parser.add_argument("variant", choices=["baseline", "fault", "allowed", "quote-control"])
parser.add_argument("--browser-modules", type=Path)
args = parser.parse_args()
evidence = Path(__file__).resolve().parent
source = evidence.parents[2] / "sources" / "pi-comfort"
extension = Path("extensions/export-to-browser.ts")
rows = [
    "parseCommandArgs", "extracts the latest", "renders markdown into",
    "session browser defaults", "a wrapped list", "a new list",
    "blocks that end a list", "CRLF input",
]
files = ["test/export-to-browser.test.mjs", "test/markdown.test.mjs"]
if args.browser_modules:
    files.append("test/browser.test.mjs")
    rows.append("session page:")

with tempfile.TemporaryDirectory(prefix="pi-comfort-path-audit-") as workdir:
    trial = Path(workdir)
    for name in ["package.json", extension, *files]:
        dest = trial / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, dest)
    shutil.copyfile(evidence / "path-probe.mjs", trial / "path-probe.mjs")
    implementation = trial / extension
    initial = implementation.read_bytes()
    digest = hashlib.sha1(f"blob {len(initial)}\0".encode() + initial).hexdigest()
    print(f"{args.variant} starts with {extension} Git blob {digest}", flush=True)
    if args.variant == "fault":
        before = 'ensureHtmlPath(expandPath(options.path, ctx.cwd)) : defaultOutputPath("response"'
        after = 'expandPath(options.path, ctx.cwd) : defaultOutputPath("response"'
    elif args.variant == "allowed":
        before = 'return extname(filePath) ? filePath : `${filePath}.html`;'
        after = 'if (extname(filePath).length > 0) return filePath;\n\treturn filePath.concat(".html");'
    elif args.variant == "quote-control":
        before = 'pathArg = end > 0 ? text.slice(1, end) : "";'
        after = 'pathArg = end > 0 ? text.slice(1, end).split(/\\s+/)[0] : "";'
    if args.variant != "baseline":
        code = implementation.read_text()
        assert code.count(before) == 1
        implementation.write_text(code.replace(before, after))
        print(f"Scratch replacement {before!r} -> {after!r}", flush=True)

    env = os.environ.copy()
    if args.browser_modules:
        for name in ("playwright", "playwright-core"):
            shutil.copytree(args.browser_modules / name, trial / "node_modules" / name)
        spec = json.loads((trial / "node_modules/playwright/package.json").read_text())
        assert spec["version"] == "1.56.1"
        print("playwright", spec["version"], flush=True)
        subprocess.run(["chromium", "--version"], check=True)
        # Playwright 1.56.1's Linux headless shell path, isolated to this trial.
        binary_dir = trial / "browsers/chromium_headless_shell-1194/chrome-linux"
        binary_dir.mkdir(parents=True)
        (binary_dir / "headless_shell").symlink_to(shutil.which("chromium"))
        env.update({
            "PLAYWRIGHT_BROWSERS_PATH": str(trial / "browsers"),
            "XDG_CACHE_HOME": str(trial / "cache"),
            "XDG_CONFIG_HOME": str(trial / "config"),
        })

    result = 0
    subprocess.run(["node", "--version"], check=True)
    for label, command in [
        ("selected-native", ["node", "--test", "--test-name-pattern=^(" + "|".join(rows) + ")", *files]),
        ("registered-command-probe", ["node", "--test", "path-probe.mjs"]),
    ]:
        print(f"{label} $ {shlex.join(command)}", flush=True)
        status = subprocess.run(command, cwd=trial, env=env, timeout=40).returncode
        print(f"{label} exit {status}", flush=True)
        result = max(result, status)
    raise SystemExit(result)
