"""Offline controls for the pinned package deployment command and its two test files.

Run from the audit root. Supply existing node_modules directories with the locked
Vitest and fast-check versions. Only the runner dependency closure is copied.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def copy_runner(dest, candidates):
    queue = ["vitest", "vite", "fast-check"]
    seen = set()
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        seen.add(name)
        source = next((p / name for p in candidates if (p / name / "package.json").is_file()), None)
        if source is None:
            continue
        target = dest / name
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copytree(source.resolve(), target)
        metadata = json.loads((target / "package.json").read_text())
        queue.extend(metadata.get("dependencies", {}))
        queue.extend(metadata.get("optionalDependencies", {}))
    for name, expected in {"vitest": "4.1.5", "fast-check": "4.7.0", "vite": "8.0.10"}.items():
        version = json.loads((dest / name / "package.json").read_text())["version"]
        assert version == expected, (name, version, expected)


def executable(path, body):
    path.write_text("#!" + sys.executable + "\n" + body)
    path.chmod(0o700)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", nargs="+", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    source = root / "sources/demoscene"
    node = shutil.which("node")
    npm = str(Path(shutil.which("npm")).resolve())
    files = [
        "package.json", "scripts/check-remote-migrations.mjs",
        "scripts/lib/pending-migrations.mjs", "src/lib/pending-migrations.ts",
        "tests/unit/pending-migrations.test.ts", "tests/unit/deploy-config.test.ts",
    ]
    tree = json.loads((root / "trees/demoscene.json").read_text())["tree"]
    names = sorted(Path(e["path"]).name for e in tree if e["path"].startswith("migrations/") and e["path"].endswith(".sql"))
    assert len(names) == 7 and names[-1] == "0007_queue_coordination.sql"
    with tempfile.TemporaryDirectory(prefix="demoscene-deploy-audit-") as td:
        work = Path(td)
        for filename in files:
            file = work / filename
            file.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(source / filename, file)
        mods = work / "node_modules"
        copy_runner(mods, args.modules)
        fake = mods / ".bin"
        fake.mkdir()
        (fake / "node").symlink_to(node)
        (fake / "sh").symlink_to("/bin/sh")
        # Only these explicit commands exist on the subprocess PATH. The real outer
        # npm, its shell, and the checked-in migration CLI perform the orchestration.
        executable(fake / "npm", """import os, sys
assert sys.argv[1] == "run" and len(sys.argv) == 3
step = sys.argv[2]
print("step", step, flush=True)
if step == "test:fast":
    sys.exit(int(os.environ.get("FAST_EXIT", "0")))
assert step in ("db:migrate:remote", "db:check:remote")
os.execv(os.environ["NODE_BIN"], [os.environ["NODE_BIN"], os.environ["NPM_CLI"], *sys.argv[1:]])
""")
        executable(fake / "npx", """import os, sys
args = sys.argv[1:]
assert args == ["wrangler", "d1", "execute", "DB", "--remote", "--json", "--config", "wrangler.jsonc", "--command", "select name from d1_migrations order by id;"]
print(os.environ["ROWS"])
""")
        executable(fake / "wrangler", """import sys
if sys.argv[1:] == ["d1", "migrations", "apply", "DB", "--remote", "--config", "wrangler.jsonc"]:
    print("effect apply-requested")
else:
    assert sys.argv[1:] == ["deploy", "--config", "wrangler.jsonc"]
    print("effect publish-requested")
""")
        migration_dir = work / "migrations"
        migration_dir.mkdir()
        for name in names:
            (migration_dir / name).touch()
        results = {}
        test_files = ["tests/unit/deploy-config.test.ts", "tests/unit/pending-migrations.test.ts"]
        env = {"PATH": str(fake), "NODE_BIN": node, "NPM_CLI": npm, "HOME": str(work), "CI": "true", "NO_COLOR": "1",
               "npm_config_cache": str(work / ".npm"), "npm_config_offline": "true", "npm_config_update_notifier": "false"}
        # Run the unmodified, non-DOM test bodies under Node using the locked test libraries.
        (work / "vitest.review.mjs").write_text("export default {test:{environment:'node',maxWorkers:1}};\n")

        def observe(label, cmd, applied=(), tests=False, fast_exit=0):
            payload = [{"success": True, "results": [{"name": name} for name in applied]}]
            rt = subprocess.run(cmd, cwd=work, env={**env, "ROWS": json.dumps(payload), "FAST_EXIT": str(fast_exit)},
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=25)
            lines = [s.strip() for s in rt.stdout.splitlines() if s.strip()]
            if tests:
                lines = [s for s in lines if any(tag in s for tag in (
                    "Test Files", "Tests ", "failed", "passed", "AssertionError", "Expected", "Received", "property:"))]
            else:
                lines = [s for s in lines if s.startswith(("step ", "effect ", "Remote D1"))]
            if not lines:
                print(label, rt.returncode, rt.stdout, file=sys.stderr)
            results[label] = {"exit": rt.returncode, "observed": lines}
            return rt.returncode, lines

        vitest = [node, str(mods / "vitest/vitest.mjs"), "run", "--config", "vitest.review.mjs", *test_files]
        deploy = [node, npm, "run", "deploy"]
        assert observe("pinned-tests", vitest, tests=True)[0] == 0
        assert observe("pinned-complete", deploy, names)[0] == 0
        assert observe("pinned-fast-failure", deploy, names, fast_exit=17) == (17, ["step test:fast"])
        code, lines = observe("pinned-partial", deploy, names[:-1])
        assert code == 1 and not any("publish-requested" in s for s in lines)
        manifest = work / "package.json"
        original = manifest.read_text()
        ordered = "npm run db:check:remote && wrangler deploy --config wrangler.jsonc"
        assert original.count(ordered) == 1
        manifest.write_text(original.replace(ordered, "wrangler deploy --config wrangler.jsonc && npm run db:check:remote"))
        assert observe("order-fault-tests", vitest, tests=True)[0] == 0
        code, lines = observe("order-fault-partial", deploy, names[:-1])
        assert code == 1 and lines.index("effect publish-requested") < lines.index("step db:check:remote")
        manifest.write_text(original.replace('"deploy": "npm run test:fast', '"deploy": "npm  run test:fast'))
        assert observe("permitted-spacing-tests", vitest, tests=True)[0] == 1
        for case, applied in [("complete", names), ("partial", names[:-1])]:
            observe("permitted-spacing-" + case, deploy, applied)
            assert results["pinned-" + case] == results["permitted-spacing-" + case]
        assert observe("permitted-spacing-fast-failure", deploy, names, fast_exit=17) == (17, ["step test:fast"])
        manifest.write_text(original)
        helper = work / "scripts/lib/pending-migrations.mjs"
        text = helper.read_text()
        assert text.count("localMigrationNames.filter(") == 1
        helper.write_text(text.replace("localMigrationNames.filter(", "localMigrationNames.slice(0, -1).filter("))
        assert observe("omitted-last-file-tests", vitest, tests=True)[0] == 0
        code, lines = observe("omitted-last-file-partial", deploy, names[:-1])
        assert code == 0 and "effect publish-requested" in lines
        # Same existing example and property through the CLI's import, to calibrate proposed proof.
        case = work / test_files[1]
        original_test = case.read_text()
        case.write_text(original_test.replace("../../src/lib/pending-migrations", "../../scripts/lib/pending-migrations.mjs"))
        assert observe("shared-import-with-fault", vitest, tests=True)[0] == 1
        helper.write_text(text)
        assert observe("shared-import-pinned", vitest, tests=True)[0] == 0
        helper.write_text(text.replace("  const appliedMigrationNameSet = new Set(appliedMigrationNames);\n", "")
                              .replace("appliedMigrationNameSet.has", "appliedMigrationNames.includes"))
        assert observe("shared-import-linear-membership", vitest, tests=True)[0] == 0
        for label, applied in [("complete", names), ("partial", names[:-1])]:
            observe("linear-membership-" + label, deploy, applied)
            assert results["pinned-" + label] == results["linear-membership-" + label]
        print(json.dumps({"node": subprocess.check_output([node, "--version"], text=True).strip(),
                          "runner": {"vitest": "4.1.5", "fast-check": "4.7.0", "vite": "8.0.10", "environment": "node"},
                          "expected_missing": names[-1], "checks": results}, indent=2))


if __name__ == "__main__":
    main()
