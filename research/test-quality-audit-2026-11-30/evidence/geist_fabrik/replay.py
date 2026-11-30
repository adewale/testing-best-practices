"""Run a bounded SQLite schema check using source copies at the frozen revision."""

import argparse
import ast
import hashlib
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources" / "geist_fabrik"
SCHEMA = "src/geistfabrik/schema.py"
TEST = "tests/unit/test_sqlite_persistence.py"
PINS = {
    SCHEMA: "176b4924c7e9ee929f8f703f1c2513fce9d85ccb",
    TEST: "902d5ef3c11a8ffa365867b9dc73208855a66543",
}


def original(path):
    data = (SOURCE / path).read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == PINS[path]
    return data


def edit(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def variant_schema(variant):
    source = original(SCHEMA).decode()
    if variant == "index-fault":
        # Only the historical upgrade is wrong. A fresh installation stays correct.
        return edit(source, 'ON links(target, source_path)"', 'ON links(source_path, target)"')
    if variant == "index-allowed":
        return edit(source, 'ON links(target, source_path)"', 'ON links(target ASC, source_path ASC)"')
    if variant == "lock-fault":
        return edit(source, 'execute("BEGIN IMMEDIATE")', 'execute("BEGIN DEFERRED")')
    if variant == "allowed":
        return edit(source, 'execute("BEGIN IMMEDIATE")', 'execute("BEGIN IMMEDIATE TRANSACTION")')
    return source


def inspect_index(work):
    from geistfabrik.schema import init_db, migrate_schema

    # The historical fixture for this path is the hand-built SQLite v5 notes
    # and links schema in the unchanged target test. Reuse its CREATE statements.
    tree = ast.parse(original(TEST))
    fixture = next(
        node for node in tree.body
        if getattr(node, "name", "") == "test_migration_v5_to_v6_adds_composite_index"
    )
    statements = [
        node.args[0].value for node in ast.walk(fixture)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and node.func.attr == "executescript"
    ]
    assert len(statements) == 1
    path = work / "historical.sqlite"
    db = sqlite3.connect(path)
    db.executescript(statements[0])
    assert db.execute("PRAGMA user_version").fetchone() == (5,)
    migrate_schema(db)
    db.close()
    # Independent published contract: CHANGELOG.md at line 996.
    expected = ["target", "source_path"]
    db = init_db(None)
    fresh = [row[2] for row in db.execute("PRAGMA index_info('idx_links_target_source')")]
    db.close()
    db = sqlite3.connect(path)
    migrated = [row[2] for row in db.execute("PRAGMA index_info('idx_links_target_source')")]
    db.close()
    print(f"ordered columns: expected={expected}, fresh={fresh}, reopened_v5_upgrade={migrated}")
    return 0 if expected == fresh == migrated else 1


def inspect_lock(work):
    from geistfabrik.schema import init_db, migrate_schema

    path = work / "locks.sqlite"
    init_db(path).close()
    migrator = sqlite3.connect(path, cached_statements=0)
    peer = sqlite3.connect(path, timeout=0)
    observations = []

    def observe(action, arg1, arg2, _db, _source):
        if action == sqlite3.SQLITE_PRAGMA and arg1.lower() == "user_version" and arg2 is None:
            try:
                peer.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as err:
                observations.append(err.sqlite_errorname)
            else:
                observations.append("writer acquired")
                peer.rollback()
        return sqlite3.SQLITE_OK

    # SQLite's authorizer identifies the actual version read. A competing
    # connection probes the live lock at that point without a clock or sleep.
    migrator.set_authorizer(observe)
    try:
        migrate_schema(migrator)
    finally:
        migrator.close()
        peer.close()
    print(f"competing writer at version read: {observations}; expected SQLITE_BUSY at every read")
    return 0 if observations and all(item == "SQLITE_BUSY" for item in observations) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=["baseline", "index-fault", "index-allowed", "lock-fault", "allowed"])
    parser.add_argument("check", choices=["native", "index", "lock"])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="geist-schema-review-") as tmp:
        work = Path(tmp)
        package = work / "geistfabrik"
        package.mkdir()
        (package / "schema.py").write_text(variant_schema(args.variant))
        sys.path.insert(0, str(work))
        print(f"{args.variant} / {args.check}: Python {sys.version.split()[0]}, SQLite {sqlite3.sqlite_version}", flush=True)
        if args.check == "index":
            return inspect_index(work)
        if args.check == "lock":
            return inspect_lock(work)
        dest = work / TEST
        dest.parent.mkdir(parents=True)
        dest.write_bytes(original(TEST))
        # Exact repository test functions with built-in tmp_path on real SQLite.
        # The heavy package exports, shared conftest, coverage and firing plugin
        # are excluded in this reduced local tier.
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                   "--noconftest", "--tb=short", TEST]
        env = {**os.environ, "PYTHONPATH": str(work), "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
        print(" ".join(command), flush=True)
        return subprocess.run(command, cwd=work, env=env, timeout=45).returncode


if __name__ == "__main__":
    sys.exit(main())
