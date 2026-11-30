"""Replay the bounded local trial against verified, read-only snapshot inputs."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "sources" / "tasche"
SNAPSHOT = "27039ff271fc60343a220ca52141fc3e4afafb30"
tree = json.loads((ROOT / "trees" / "tasche.json").read_text())
assert tree["sha"] == SNAPSHOT and not tree.get("truncated")
blobs = {item["path"]: item["sha"] for item in tree["tree"] if item["type"] == "blob"}
inputs = [
    "conftest.py", "pyproject.toml", "tests/__init__.py", "tests/conftest.py",
    "tests/sqlite_d1.py", "tests/unit/__init__.py", "tests/unit/test_preferences.py",
    "tests/unit/test_stats.py", "src/__init__.py", "src/preferences/__init__.py",
    "src/preferences/routes.py", "src/stats/__init__.py", "src/stats/routes.py",
    "src/auth/__init__.py", "src/auth/dependencies.py", "src/auth/session.py",
    "src/utils.py", "src/wrappers.py", "src/wide_event.py",
    *sorted(path for path in blobs if path.startswith("migrations/") and path.endswith(".sql")),
]

def change(path, before, after):
    original = path.read_text()
    assert original.count(before) == 1, before
    path.write_text(original.replace(before, after))

def run(work, selection, expected):
    command = [sys.executable, "-s", "-m", "pytest", "-p", "pytest_asyncio.plugin",
               "-p", "no:cacheprovider", "-q", "-s", "--tb=short", *selection]
    env = dict(os.environ, PYTHONPATH="/tmp/tasche-audit-locked",
               PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    print("$", " ".join(command), flush=True)
    result = subprocess.run(command, cwd=work, env=env, timeout=25)
    print(f"observed pytest exit {result.returncode}; expected {expected}", flush=True)
    return result.returncode == expected

def main(mode):
    assert mode in {"baseline", "preference-fault", "preference-allowed", "stats-fault"}
    with tempfile.TemporaryDirectory(prefix="tasche-quality-") as scratch:
        work = Path(scratch)
        for name in inputs:
            raw = (SOURCE / name).read_bytes()
            digest = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            assert digest == blobs[name], name
            copy = work / name
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes(raw)
        witness = "tests/unit/test_voice_readback.py"
        shutil.copyfile(HERE / "test_voice_readback.py", work / witness)
        preferences = "tests/unit/test_preferences.py"
        stats = "tests/unit/test_stats.py"
        route = work / "src/preferences/routes.py"
        if mode == "baseline":
            return run(work, [preferences, stats], 0) and run(work, [witness], 0)
        if mode == "stats-fault":
            change(work / "src/stats/routes.py",
                   '"FROM articles WHERE user_id = ? AND reading_status = \'archived\'"',
                   '"FROM articles WHERE user_id = ?"')
            return run(work, [stats + "::TestTotals::test_words_read_sums_archived_articles_only"], 1)
        conflict = "ON CONFLICT(user_id) DO UPDATE SET tts_voice = ?, updated_at = ?"
        binding = "user_id, tts_voice, now, now, tts_voice, now)"
        if mode == "preference-fault":
            change(route, conflict, "ON CONFLICT(user_id) DO UPDATE SET updated_at = ?")
            change(route, binding, "user_id, tts_voice, now, now, now)")
            return run(work, [preferences], 0) and run(work, [witness], 1)
        change(route, conflict, "on conflict(user_id) do update set tts_voice = ?, updated_at = ?")
        return run(work, [preferences], 1) and run(work, [witness], 0)

if __name__ == "__main__":
    raise SystemExit(0 if main(sys.argv[1]) else 1)
