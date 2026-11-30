#!/usr/bin/env python3
"""Exercise Bobbin's actual shell generator and /bin/sh with a local SQLite CLI stand-in."""
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile


def sqlite_npx():
    args = sys.argv[1:]
    assert args[:2] == ["wrangler", "d1"] and "--local" in args and "--remote" not in args
    assert Path(args[args.index("--config") + 1]).is_file()
    db = sqlite3.connect(os.environ["BOBBIN_REPLAY_DB"])
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    if args[2] == "execute" and "--json" in args:
        rows = db.execute(args[args.index("--command") + 1]).fetchall()
        print(json.dumps([{"results": [dict(row) for row in rows]}]))
    elif args[2] == "export":
        table = next(arg.removeprefix("--table=") for arg in args if arg.startswith("--table="))
        assert table in {"episodes", "chunks", "topics"}
        out = next(arg.removeprefix("--output=") for arg in args if arg.startswith("--output="))
        lines = [line for line in db.iterdump() if line.startswith(f'INSERT INTO "{table}"')]
        Path(out).write_text("\n".join(lines) + "\n")
    elif args[2] == "execute" and "--file" in args:
        file = Path(args[args.index("--file") + 1])
        try:
            db.executescript(file.read_text())
        except (OSError, sqlite3.Error) as error:
            print(f"{file}: {error}", file=sys.stderr)
            return 1
        print(f"{file}: imported")
    else:
        raise ValueError("unsupported fixture operation")
    return 0


def run(cmd, path, env):
    result = subprocess.run(cmd, cwd=path, env=env, text=True, capture_output=True)
    print("+", " ".join(map(str, cmd)), flush=True)
    if result.stderr:
        print(result.stderr.strip(), flush=True)
    if result.stdout:
        print(result.stdout.strip(), flush=True)
    print("exit", result.returncode, flush=True)
    return result.returncode


def replay(case):
    root = Path(__file__).resolve().parents[3] / "sources" / "bobbin"
    with tempfile.TemporaryDirectory(prefix="bobbin-restore-") as name:
        work = Path(name)
        (work / "bin").mkdir()
        (work / "scripts").mkdir()
        for filename in ["package.json", "scripts/export-rollback-bundle.mjs"]:
            shutil.copyfile(root / filename, work / filename)
        npx = work / "bin/npx"
        shutil.copyfile(__file__, npx)
        npx.chmod(0o755)
        config = work / "wrangler.jsonc"
        config.write_text("{}\n")
        env = dict(os.environ, PATH=str(npx.parent) + os.pathsep + os.environ["PATH"],
                   BOBBIN_REPLAY_DB=str(work / "source.sqlite"), npm_config_offline="true", npm_config_update_notifier="false")
        for command in [
            ["git", "init", "--quiet"],
            ["git", "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
             "commit", "--allow-empty", "--quiet", "-m", "ephemeral fixture"],
        ]:
            subprocess.run(command, cwd=work, env=env, check=True)
        schema = """
          CREATE TABLE episodes (id INTEGER PRIMARY KEY);
          CREATE TABLE chunks (id INTEGER PRIMARY KEY, episode_id INTEGER REFERENCES episodes(id));
          CREATE TABLE topics (id INTEGER PRIMARY KEY);
        """
        for db_name in ["source.sqlite", "restored.sqlite"]:
            with sqlite3.connect(work / db_name) as db:
                db.executescript(schema)
                if db_name == "source.sqlite":
                    db.executescript("INSERT INTO episodes VALUES (41); INSERT INTO chunks VALUES (73,41); INSERT INTO topics VALUES (67);")
        rc = run(["npm", "run", "snapshot:rollback", "--", "--config", str(config), "--outdir", "bundles"], work, env)
        if rc:
            return rc
        bundle, = (work / "bundles").iterdir()
        manifest = json.loads((bundle / "manifest.json").read_text())
        assert manifest["restoreOrder"] == ["episodes", "chunks", "topics"]
        print("Generated restore.sh:\n" + (bundle / "restore.sh").read_text(), flush=True)
        if case == "missing-early-file":
            (bundle / "tables/episodes.sql").rename(bundle / "held-out.sql")
        elif case == "missing-final-file":
            (bundle / "tables/topics.sql").rename(bundle / "held-out.sql")
        env["BOBBIN_REPLAY_DB"] = str(work / "restored.sqlite")
        rc = run(["/bin/sh", "restore.sh"], bundle, env)
        with sqlite3.connect(work / "restored.sqlite") as db:
            counts = {name: db.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
                      for name in ["episodes", "chunks", "topics"]}
        print("Restored row counts", json.dumps(counts), flush=True)
        if case == "baseline":
            assert rc == 0 and counts == {"episodes": 1, "chunks": 1, "topics": 1}
        elif case == "missing-final-file":
            assert rc != 0 and counts == {"episodes": 1, "chunks": 1, "topics": 0}
        elif rc == 0 and counts != {"episodes": 1, "chunks": 1, "topics": 1}:
            print("Independent witness FAIL: incomplete restore reported success", flush=True)
            return 1
        else:
            assert rc != 0
        return 0


if __name__ == "__main__":
    if Path(sys.argv[0]).name == "npx":
        sys.exit(sqlite_npx())
    assert len(sys.argv) == 2 and sys.argv[1] in {"baseline", "missing-early-file", "missing-final-file"}
    sys.exit(replay(sys.argv[1]))
