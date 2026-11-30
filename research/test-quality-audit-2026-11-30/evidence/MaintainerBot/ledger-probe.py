"""Run the pinned rejection-ledger CLI and its focused Vitest file offline."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


root = Path(__file__).resolve().parents[3]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source", type=Path, default=root / "sources/MaintainerBot")
parser.add_argument("--installed", type=Path, required=True,
                    help="existing project installation with the checked-out package.json and pnpm-lock.yaml")
parser.add_argument("--pnpm", type=Path, required=True, help="pnpm 9.12.3 bin/pnpm.cjs")
args = parser.parse_args()
for name in ("package.json", "pnpm-lock.yaml"):
    if (args.source / name).read_bytes() != (args.installed / name).read_bytes():
        raise SystemExit(f"installation metadata does not match the frozen {name}")

fp = "adewale/bravo:missing-ci:add-basic-ci-checks"
fields = [fp, "Tracked elsewhere", "adewale/bravo"]
node = shutil.which("node")
pnpm = [node, str(args.pnpm.resolve())]
native = [node, "node_modules/vitest/vitest.mjs", "run", "tests/rejections.test.ts"]
consumer = """
import { readFileSync } from 'node:fs';
import { rejectedFingerprints, buildDeterministicReport } from './src/maintenance/daily.ts';
const { deterministicSnapshot: s } = JSON.parse(readFileSync('tests/fixtures/golden-run-context.json'));
const raw = readFileSync('data/rejections.json', 'utf8');
const fp = process.argv[1];
function hasTarget(rejections) {
  return buildDeterministicReport(s.repos, s.openIssues, s.openPullRequests, rejections)
    .recommendations.some(item => item.fingerprint === fp);
}
console.log(JSON.stringify({
  read: [...rejectedFingerprints(raw)],
  proposedBeforeLedger: hasTarget(new Set()),
  proposedAfterLedger: hasTarget(rejectedFingerprints(raw))
}));
"""

with tempfile.TemporaryDirectory(prefix="mb-ledger-nov30-") as tmp:
    repo = Path(tmp)
    # No dependency installation, provider credentials, live fetch or shared writable cache.
    env = {"PATH": os.environ["PATH"], "CI": "true", "NO_COLOR": "1",
           "NO_UPDATE_NOTIFIER": "1", "npm_config_offline": "true",
           "XDG_CACHE_HOME": str(repo / ".cache"), "XDG_CONFIG_HOME": str(repo / ".config")}
    guard = repo / "no-fetch.cjs"
    guard.write_text("globalThis.fetch = () => { throw new Error('unexpected network fetch'); };\n")
    env["NODE_OPTIONS"] = f"--require={guard}"
    for name in ("package.json", "vite.config.ts", "scripts/reject.mjs", "data/rejections.json",
                 "tests/rejections.test.ts", "tests/fixtures/golden-run-context.json",
                 "src/maintenance/daily.ts", "src/maintenance/schemas.ts",
                 "src/agents/report-analyst.ts", "src/providers.ts"):
        dst = repo / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.source / name, dst)
    shutil.copytree(args.installed / "node_modules", repo / "node_modules", symlinks=True,
                    ignore=shutil.ignore_patterns(".vite", ".vite-temp"))

    def run(label, command, expect):
        proc = subprocess.run(command, cwd=repo, env=env, capture_output=True, text=True, timeout=100)
        output = re.sub(r"\x1b\[[0-9;]*m", "", proc.stdout + proc.stderr).replace(tmp, "<trial>")
        print(f"\n{label}  exit={proc.returncode}\n{output.strip()}", flush=True)
        if proc.returncode != expect:
            raise RuntimeError(f"{label} expected exit {expect}, got {proc.returncode}")
        return output

    def ledger():
        return json.loads((repo / "data/rejections.json").read_text())

    def seed():
        shutil.copyfile(args.source / "data/rejections.json", repo / "data/rejections.json")

    def observe(label, fingerprint, expected_visible):
        record = ledger()["rejected"][0]
        values = [record[key] for key in ("fingerprint", "reason", "repo")]
        print(f"{label} persisted fingerprint, reason, repo = {json.dumps(values)}", flush=True)
        assert values == (fields if fingerprint == fp else ["--", fp, fields[1]])
        seen = json.loads(run(label + " reader and report", [node, "--input-type=module", "-e", consumer, fp], 0))
        assert seen == {"read": [fingerprint], "proposedBeforeLedger": True,
                        "proposedAfterLedger": expected_visible}

    def replace_once(name, old, new):
        path = repo / name
        original = path.read_text()
        assert original.count(old) == 1
        path.write_text(original.replace(old, new))

    run("node", [node, "--version"], 0)
    assert run("pnpm", [*pnpm, "--version"], 0).strip() == "9.12.3"
    run("pinned native baseline", native, 0)
    help_text = run("pinned usage", [*pnpm, "run", "reject"], 1)
    assert "Usage: pnpm run reject -- <fingerprint> [reason] [repo]" in help_text
    assert ledger()["rejected"] == []
    run("pinned advertised command", [*pnpm, "run", "reject", "--", *fields], 0)
    observe("advertised command", "--", True)
    seed()
    run("pinned command without separator", [*pnpm, "run", "reject", *fields], 0)
    observe("command without separator", fp, False)
    run("allowed maintainer update, unchanged native tests", native, 1)

    # A positive control for the distinctions the original tests should preserve.
    seed()
    reader_file = "src/maintenance/daily.ts"
    replace_once(reader_file, "JSON.parse(rejectionsJson).rejected", "JSON.parse(rejectionsJson).examples")
    run("wrong active namespace, unchanged native tests", native, 1)
    shutil.copyfile(args.source / reader_file, repo / reader_file)

    # Two isolated diagnostic edits; neither changes a target file.
    writer_file = "scripts/reject.mjs"
    replace_once(writer_file, "process.argv.slice(2);",
                 "process.argv.slice(process.argv[2] === '--' ? 3 : 2);")
    run("diagnostic writer advertised command", [*pnpm, "run", "reject", "--", *fields], 0)
    observe("diagnostic writer", fp, False)
    run("diagnostic writer repeat", [*pnpm, "run", "reject", *fields], 0)
    assert len(ledger()["rejected"]) == 1
    print("diagnostic writer: one active record after both invocations", flush=True)
    replace_once("tests/rejections.test.ts", "expect(rejectedFingerprints(committed)).toEqual(new Set());",
                 """const mixed = JSON.stringify({
      version: 1,
      rejected: [{ fingerprint: README_FINGERPRINT }],
      examples: [...JSON.parse(committed).examples, { fingerprint: CI_FINGERPRINT }],
    });
    expect(rejectedFingerprints(mixed)).toEqual(new Set([README_FINGERPRINT]));""")
    run("allowed update, diagnostic mixed-fixture test", native, 0)
    replace_once(reader_file, "JSON.parse(rejectionsJson).rejected", "JSON.parse(rejectionsJson).examples")
    run("same wrong namespace, diagnostic mixed-fixture test", native, 1)
