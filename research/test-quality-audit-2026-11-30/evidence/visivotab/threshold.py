"""Run the PR's existing threshold test in a private checkout with local dependencies."""
from pathlib import Path
import os
import subprocess
import sys

root = Path(sys.argv[1])
mode = sys.argv[2]
assert mode in ("baseline", "fault", "allowed")
source = root / "src" / "photo-cache.js"
original = source.read_bytes()
needle = b"widthO > 1280"
assert original.count(needle) == 1
changes = {"baseline": needle, "fault": b"widthO >= 1280", "allowed": b"widthO >= 1281"}
env = {**os.environ, "npm_config_offline": "true", "npm_config_update_notifier": "false"}
try:
    if mode != "baseline":
        source.write_bytes(original.replace(needle, changes[mode]))
    rc = subprocess.run(["npm", "test", "--", "test/photo-cache.test.js", "-t", "uses original at exactly 1280px width"], cwd=root, env=env).returncode
finally:
    if mode != "baseline":
        source.write_bytes(original)
print(f"{mode} process exit {rc}", flush=True)
sys.exit(rc)
