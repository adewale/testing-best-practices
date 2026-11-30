"""Run the pinned Node test file with a private copy of the cached Vitest dependencies."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("case", choices=("baseline", "omit-first", "alternate-order", "reverse-edges"))
parser.add_argument("--modules", type=Path, default=Path("/tmp/yaketaudit-pjzszay6/source/node_modules"))
args = parser.parse_args()
root = Path(__file__).resolve().parents[3] / "sources" / "bobbin"
cache = args.modules
lock = json.loads((root / "package-lock.json").read_text())["packages"]

with tempfile.TemporaryDirectory(prefix="bobbin-test-") as temp:
    scratch = Path(temp)
    files = ["package.json", "vitest.node.config.ts", "scripts/pipeline-tooling.test.ts",
             "scripts/compare-pipeline-baselines.mjs", "scripts/audit-invariant-metrics.mjs",
             "scripts/export-rollback-bundle.mjs"]
    for name in files:
        out = scratch / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, out)

    todo = ["vitest"]
    used = set()
    deviations = {}
    while todo:
        name = todo.pop()
        if name in used:
            continue
        used.add(name)
        path = cache / name
        manifest = json.loads((path / "package.json").read_text())
        expected = lock["node_modules/" + name]["version"]
        if manifest["version"] != expected:
            deviations[name] = f"{manifest['version']} (lock {expected})"
        destination = scratch / "node_modules" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(path, destination, ignore=shutil.ignore_patterns("node_modules"))
        dependencies = dict(manifest.get("dependencies", {}))
        dependencies.update(manifest.get("optionalDependencies", {}))
        dependencies.update(manifest.get("peerDependencies", {}))
        todo.extend(k for k in dependencies if "node_modules/" + k in lock and (cache / k / "package.json").is_file())
    bin_dir = scratch / "node_modules" / ".bin"
    bin_dir.mkdir()
    (bin_dir / "vitest").symlink_to("../vitest/vitest.mjs")
    print(f"Vitest {lock['node_modules/vitest']['version']}, private copies of {len(used)} cached packages", flush=True)
    print("Cached versions differing from lock:", json.dumps(deviations, sort_keys=True), flush=True)
    exporter = scratch / "scripts/export-rollback-bundle.mjs"
    source = exporter.read_text()
    if args.case == "omit-first":
        assert source.count("return ordered;") == 1
        exporter.write_text(source.replace("return ordered;", "return ordered.slice(1);"))
    elif args.case == "reverse-edges":
        assert source.count("return ordered;") == 1
        exporter.write_text(source.replace("return ordered;", "return ordered.reverse();"))
    elif args.case == "alternate-order":
        assert source.count(".sort()") == 2
        exporter.write_text(source.replace(".sort()", ".sort((a, b) => b.localeCompare(a))"))
    cmd = ["npm", "run", "test:real", "--", "scripts/pipeline-tooling.test.ts"]
    env = dict(os.environ, npm_config_offline="true", CI="true", NO_COLOR="1")
    print("+", " ".join(cmd), flush=True)
    test = subprocess.run(cmd, cwd=scratch, env=env)
    print("native Vitest exit", test.returncode, flush=True)
    witness = """
      import { buildRestoreOrder } from "./scripts/export-rollback-bundle.mjs";
      import assert from "node:assert/strict";
      const names = ["chunks", "episodes", "chunk_topics", "topics"];
      const edges = {chunks:[{parentTable:"episodes"}], chunk_topics:[{parentTable:"chunks"},{parentTable:"topics"}]};
      const plan = buildRestoreOrder(names, edges);
      console.log("returned plan", JSON.stringify(plan));
      assert.deepEqual([...plan].sort(), [...names].sort(), "restore each exported table exactly once");
      for (const [child, parents] of Object.entries(edges)) {
        for (const {parentTable} of parents) assert.ok(plan.indexOf(parentTable) < plan.indexOf(child));
      }
    """
    check = subprocess.run(["node", "--input-type=module", "-e", witness], cwd=scratch)
    print("membership and precedence witness exit", check.returncode, flush=True)
    raise SystemExit(test.returncode or check.returncode)
