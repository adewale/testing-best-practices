"""Run selected native checks on read-only-input copies in a temporary directory."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import tempfile

EVIDENCE = Path(__file__).resolve().parent
ROOT = EVIDENCE.parents[2]
SOURCE = ROOT / "sources/agentic-mermaid"
BUN = Path("/workspace/mermaid-skill-comparison-2026-11-27/toolchain/node_modules/bun/bin/bun.exe")
DEPENDENCIES = Path("/workspace/pr623-dual-audit-2026-11-28/ours-audit/runtime/node_modules")
TEST = "src/__tests__/sankey-parser.test.ts"
PARSER = "src/sankey/parser.ts"
FILES = [
    TEST, PARSER, "bunfig.toml", "src/__tests__/fc-seed.preload.ts",
    "src/shared/grammar-text.ts", "src/shared/accessibility-directives.ts",
    "src/shared/syntax-error.ts", "src/shared/parser-observation.ts",
    "src/shared/mermaid-entities.ts", "src/sankey/types.ts",
]


def run(directory, label, files, expected_exit, pattern=None):
    command = [str(BUN), "test", "--timeout", "30000"]
    if pattern:
        command += ["--test-name-pattern", pattern]
    command += files
    env = {**os.environ, "BUN_INSTALL_CACHE_DIR": str(directory / ".bun-cache"),
           "BUN_CONFIG_NO_INSTALL": "1", "NO_COLOR": "1"}
    result = subprocess.run(command, cwd=directory, env=env, capture_output=True, text=True, timeout=45)
    print(f"\n{label}\n$ {' '.join(command)}\n{result.stdout}{result.stderr}\nexit={result.returncode}", flush=True)
    if result.returncode != expected_exit:
        raise RuntimeError(f"{label}: unexpected exit {result.returncode}")


if __name__ == "__main__":
    tree = json.loads((ROOT / "trees/agentic-mermaid.json").read_text())
    assert tree["sha"] == "9069a4a54702e2a6e22d24f622bd7fc567eccaf2"
    blobs = {item["path"]: item["sha"] for item in tree["tree"] if item["type"] == "blob"}
    print(f"Bun {subprocess.check_output([BUN, '--version'], text=True).strip()}; frozen tree {tree['sha']}")
    with tempfile.TemporaryDirectory(prefix="mermaid-sankey-audit-") as scratch:
        work = Path(scratch)
        for relative in FILES:
            content = (SOURCE / relative).read_bytes()
            assert hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest() == blobs[relative]
            dest = work / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content)
        for package, version in {"entities": "7.0.1", "fast-check": "4.6.0", "pure-rand": "8.0.0"}.items():
            assert json.loads((DEPENDENCIES / package / "package.json").read_text())["version"] == version
            shutil.copytree(DEPENDENCIES / package, work / "node_modules" / package)
        shutil.copyfile(EVIDENCE / "row.test.ts", work / "row.test.ts")
        parser = work / PARSER
        pinned = parser.read_text()
        run(work, "pinned native owner file", [TEST], 0)
        run(work, "pinned documented numeric diagnostics", ["row.test.ts"], 1, "diagnostic identifies")
        run(work, "allowed notation and line endings on pinned code", ["row.test.ts"], 0, "accepted value")

        old = 'Sankey flow "${source}" -> "${target}" has invalid value'
        new = 'Sankey row ${rowNumber}: flow "${source}" -> "${target}" has invalid value'
        assert pinned.count(old) == 2
        repaired = pinned.replace(old, new)
        parser.write_text(repaired)
        run(work, "row-sensitive control on a scratch repair", [TEST, "row.test.ts"], 0)

        parser.write_text(pinned.replace(old, new.replace("${rowNumber}", "${i + 1}")))
        run(work, "last row substituted for starting row, existing owner tests", [TEST], 0)
        run(work, "last row substituted for starting row, documented diagnostic", ["row.test.ts"], 1, "diagnostic identifies")

        # Ordinary whitespace cleanup that loses literal indent in CSV labels.
        old_line = r"row += `\n${lines[i]!.replace(/\r$/, '')}`"
        new_line = r"row += `\n${lines[i]!.trim()}`"
        assert pinned.count(old_line) == 1
        parser.write_text(pinned.replace(old_line, new_line))
        run(work, "continuation trim, existing owner file", [TEST], 1)
