"""Replay the selected native Flux Search tests in disposable worktrees. No installs."""
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile

EVIDENCE = Path(__file__).resolve().parent
ROOT = EVIDENCE.parents[2]
NATIVE = [
    "test/hybrid-ranker.test.ts", "test/topic-boost.test.ts",
    "test/vector-search.test.ts", "test/semantic-threshold.test.ts",
]
EXTRA = "test/multiple-chunks.test.ts"
RANKER = "src/lib/hybrid-ranker.ts"
SUITE_INPUTS = [
    "package.json", "vitest.config.ts", "tsconfig.json", RANKER,
    "src/routes/search.ts", "src/lib/vector-search.ts", "src/lib/query-parser.ts",
    "src/db/queries.ts", "src/db/topic-queries.ts", "src/lib/sections.ts",
    "src/lib/topic-similarity.ts", "src/lib/emoji.ts", "src/lib/normalizer.ts",
    "src/crawler/crawl-client.ts", "test/helpers-d1.ts", "test/helpers-search-route.ts",
    "test/helpers.ts", "test/setup/no-network.ts", "test/audit-fixes.test.ts", *NATIVE,
]
VARIANTS = {
    "baseline": None,
    "fault": ("      score += BOOSTS.multiChunkSupport;\n", ""),
    "allowed": ("semantic.chunkCount > 1", "semantic.chunkCount >= 2"),
    "topic-keeper": ("        score += BOOSTS.topicMatch;\n", ""),
}


def copy_packages(base, dest, names):
    pending = list(names)
    while pending:
        name = pending.pop()
        orig, copied = base / name, dest / name
        if copied.exists() or not (orig / "package.json").is_file():
            continue
        copied.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(orig, copied)
        meta = json.loads((copied / "package.json").read_text())
        pending.extend(meta.get("dependencies", {}))
        pending.extend(meta.get("optionalDependencies", {}))


def stage(source, case, variant):
    migrations = re.findall(r"'([0-9]+_[a-z0-9_]+\.sql)'", (source / "test/helpers-d1.ts").read_text())
    for name in SUITE_INPUTS + ["migrations/" + filename for filename in migrations]:
        dest = case / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, dest)
    shutil.copyfile(EVIDENCE / "multiple-chunks.test.ts", case / EXTRA)
    if variant != "baseline":
        old, new = VARIANTS[variant]
        path = case / RANKER
        before = path.read_text()
        assert before.count(old) == 1, "The selected production line changed"
        path.write_text(before.replace(old, new))


def run(case, files, extra=(), expected_failure=None):
    cmd = ["npm", "test", "--", "--project", "unit", "--maxWorkers=1", *files, *extra]
    print("$ " + shlex.join(cmd), flush=True)
    env = dict(os.environ, NO_COLOR="1", FORCE_COLOR="0", npm_config_offline="true",
               npm_config_update_notifier="false")
    result = subprocess.run(cmd, cwd=case, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=90)
    print(result.stdout, end="")
    print("exit", result.returncode, flush=True)
    if expected_failure and expected_failure not in result.stdout:
        raise SystemExit(f"Expected assertion evidence missing: {expected_failure}")
    return result.returncode


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--variant", choices=VARIANTS)
    args.add_argument("--source", type=Path, default=ROOT / "sources/flux-search")
    args.add_argument("--vitest-modules", type=Path, default=Path("/tmp/yaketaudit-pjzszay6/source/node_modules"))
    args.add_argument("--fast-check-modules", type=Path, default=Path("/tmp/keyboardia-v2-worker-deps/node_modules"))
    args.add_argument("--hono-package", type=Path, default=Path("/tmp/flux-pinned-hono-gqf2atxb/package"))
    opts = args.parse_args()
    with tempfile.TemporaryDirectory(prefix="flux-ranking-audit-") as scratch:
        parent = Path(scratch)
        modules = parent / "node_modules"
        copy_packages(opts.vitest_modules, modules, ["vitest", "vite"])
        copy_packages(opts.fast_check_modules, modules, ["fast-check"])
        shutil.copytree(opts.hono_package, modules / "hono")
        (modules / ".bin").mkdir()
        (modules / ".bin/vitest").symlink_to("../vitest/vitest.mjs")
        versions = {p: json.loads((modules / p / "package.json").read_text())["version"]
                    for p in ["vitest", "vite", "hono", "fast-check"]}
        print("Runtime:", subprocess.check_output(["node", "--version"], text=True).strip(), versions, flush=True)
        for variant in ([opts.variant] if opts.variant else VARIANTS):
            print("\nVariant:", variant, "change:", VARIANTS[variant], flush=True)
            case = parent / variant
            stage(opts.source, case, variant)
            if variant == "topic-keeper":
                status = run(case, ["test/topic-boost.test.ts"], expected_failure="expected 'a' to be 'b'")
                if status != 1:
                    raise SystemExit(f"Expected the existing topic-boost test to reject a missing bonus, got {status}")
                continue
            native = run(case, NATIVE)
            property_status = run(case, ["test/audit-fixes.test.ts"], ["-t", "adding a boost never lowers score"])
            wrong_order = "second qualifying chunk: expected [ 'single', 'multiple' ]"
            witness = run(case, [EXTRA], ["--disableConsoleIntercept"],
                          expected_failure=wrong_order if variant == "fault" else None)
            expected = (0, 0, 1 if variant == "fault" else 0)
            if (native, property_status, witness) != expected:
                raise SystemExit(f"Unexpected status for {variant}; expected {expected}")


if __name__ == "__main__":
    main()
