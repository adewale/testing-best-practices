"""Run the original desktop iron-cell test against the isolated real phase page."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from threading import Thread


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "sources/atlas"
DEPS = Path(os.environ.get("ATLAS_DEPS", "/tmp/atlas-assessment-hfe7tg/node_modules"))
with tempfile.TemporaryDirectory(prefix="atlas-desktop-test-") as tmp:
    trial = Path(tmp)
    for pkg in ("@playwright/test", "playwright", "playwright-core"):
        shutil.copytree(DEPS / pkg, trial / "node_modules" / pkg, symlinks=True)
    for rel in ("package.json", "tests/e2e/temperature-slider.spec.ts", "tests/e2e/fixtures.ts", "tests/fonts/index.ts"):
        dst = trial / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / rel, dst)
    site = trial / "site"
    site.mkdir()
    (site / "phase-landscape").mkdir()
    (site / "phase-landscape/index.html").write_text('<div id="app"></div><script src="/bundle.js"></script>')
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=site))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        config = {
            "testDir": "tests/e2e", "retries": 0,
            "projects": [{"name": "desktop", "use": {"baseURL": base, "viewport": {"width": 1280, "height": 720},
                "launchOptions": {"executablePath": os.environ.get("CHROMIUM_BIN", "/usr/bin/chromium")}}}],
        }
        (trial / "audit.config.cjs").write_text("module.exports = " + json.dumps(config))
        for mode in ("baseline", "control", "grid-fault"):
            subprocess.run(["node", str(HERE / "stp-summary.cjs"), mode, str(site / "bundle.js")], check=True, cwd=trial)
            cmd = ["node", "node_modules/@playwright/test/cli.js", "test", "--config=audit.config.cjs", "--project=desktop",
                   "tests/e2e/temperature-slider.spec.ts", "--grep", "clicking ruler changes cell colours"]
            print(mode, "$", " ".join(cmd), flush=True)
            p = subprocess.run(cmd, cwd=trial)
            print("exit", p.returncode, flush=True)
            assert p.returncode == (1 if mode == "grid-fault" else 0)
    finally:
        server.shutdown()
        server.server_close()
