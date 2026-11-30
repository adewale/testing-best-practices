"""Replay the audit with temporary copies of the frozen files and existing dependencies.

Run python3 replay.py all for every case, or select a case to receive its native exit.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "sources" / "print-with-poppy"
CACHED = Path("/tmp/print-with-poppy-audit-_gj03xlk/node_modules")
IMAGE = Path("/opt/codex/cua_node/lib/node_modules")
CASES = {
    "native": (False, 0),
    "as-written": (False, 0),
    "fault-as-written": (True, 0),
    "counts": (False, 0),
    "fault-counts": (True, 1),
    "reordered": (False, 0),
    "absent": (False, 0),
    "empty": (False, 1),
    "updated": (False, 0),
}


def stage_dependencies(work):
    for origin, packages in [
        (CACHED, ["tsx", "esbuild", "@esbuild/linux-x64", "stripe", "better-sqlite3", "node-addon-api", "zod"]),
        (IMAGE, ["sharp", "@img/colour", "@img/sharp-libvips-linux-x64", "@img/sharp-linux-x64", "detect-libc", "semver"]),
    ]:
        for name in packages:
            dest = work / "node_modules" / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(origin / name, dest)
    # The audited shipment path reads its complete demo configuration from the
    # environment. No installed dotenv is present. Do not read a workstation .env.
    dotenv = work / "node_modules" / "dotenv"
    dotenv.mkdir()
    (dotenv / "package.json").write_text('{"type":"module","exports":{"./config":"./config.js"}}')
    (dotenv / "config.js").write_text("export {};\n")


def stage_product(target):
    shutil.copy2(SOURCE / "package.json", target / "package.json")
    pending = [SOURCE / name for name in ("tests/order-copy.test.ts", "tests/receipt.test.ts",
                                           "server/store.ts", "server/worker.ts", "server/commerce.ts")]
    seen = set()
    while pending:
        src = pending.pop()
        if src in seen:
            continue
        seen.add(src)
        dst = target / src.relative_to(SOURCE)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        for relative in re.findall(r"""['"](\.\.?/[^'"\n]+\.js)['"]""", src.read_text()):
            pending.append((src.parent / relative).with_suffix(".ts").resolve())
    for name in ["fixture.mts", "probe.mts"]:
        shutil.copyfile(HERE / name, target / name)
    commerce = (SOURCE / "tests/commerce.test.ts").read_text()
    start = commerce.index('test("partial shipments retain state')
    end = commerce.index('\ntest("Stripe webhook signature', start)
    body = commerce[start:end]
    assert body.endswith("});\n")
    header = ('import {test, after} from "node:test";\n'
              'import assert from "node:assert/strict";\n'
              'import {store, worker, snapshot, orderId} from "./fixture.mts";\n'
              'after(() => {\n'
              ' const row = store.db.prepare("SELECT count(*) n FROM jobs WHERE id=?")'
              '.get("email-shipment:" + orderId + ":partial-2:untracked");\n'
              ' console.log(JSON.stringify({row, originalPredicate: row && true, ...snapshot()}));\n'
              ' store.db.close();\n'
              '});\n')
    (target / "focused.test.ts").write_text(header + body)


def main():
    selected = sys.argv[1] if len(sys.argv) == 2 else "all"
    names = list(CASES) if selected == "all" else [selected]
    if any(name not in CASES for name in names):
        raise SystemExit("Choose all or " + ", ".join(CASES))
    print("Node", subprocess.check_output(["node", "--version"], text=True).strip(), flush=True)
    print("tsx", json.loads((CACHED / "tsx/package.json").read_text())["version"], flush=True)
    with tempfile.TemporaryDirectory(prefix="poppy-shipment-audit-") as tmp:
        work = Path(tmp)
        stage_dependencies(work)
        baseline = work / "baseline"
        baseline.mkdir()
        stage_product(baseline)
        fault = work / "fault"
        shutil.copytree(baseline, fault)
        actions = fault / "server/job-actions.ts"
        original = actions.read_text()
        before = "for (const s of shipped)"
        assert original.count(before) == 1
        actions.write_text(original.replace(before, "for (const s of shipped.filter(s => s.tracking?.number))"))
        runner = ["node", str(work / "node_modules/tsx/dist/cli.mjs")]
        unexpected = False
        for name in names:
            is_fault, expected = CASES[name]
            if name == "native":
                args = ["--test", "tests/order-copy.test.ts", "tests/receipt.test.ts"]
            elif name.endswith("as-written"):
                args = ["--test", "focused.test.ts"]
            else:
                args = ["probe.mts", name.removeprefix("fault-")]
            env = {
                "PATH": os.environ["PATH"], "TSX_DISABLE_CACHE": "1",
                "APP_MODE": "demo", "APP_SECRET": "audit-local", "DATA_DIR": str(work / ("db-" + name)),
                "PUBLIC_URL": "http://localhost:5173", "AGENT_SANDBOX": "false",
                "SANDBOX_EMAIL_DELIVERY": "false", "TMPDIR": str(work),
            }
            print(f"\n{name} | {'fault' if is_fault else 'baseline'} | tsx {' '.join(args)}", flush=True)
            result = subprocess.run(runner + args, cwd=fault if is_fault else baseline,
                                    env=env, stderr=subprocess.STDOUT, timeout=45)
            print("observed exit", result.returncode, flush=True)
            if selected != "all":
                return result.returncode
            unexpected |= result.returncode != expected
        return int(unexpected)


if __name__ == "__main__":
    sys.exit(main())
