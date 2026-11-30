"""Run focused native Vitest controls using a local installation and disposable source copies."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "sources" / "yaket"
TESTS = [
    "test/highlight.test.ts", "test/docs-sync.test.ts", "test/dedup-boundaries.test.ts",
    "test/candidate-construction.test.ts", "test/candidate-ordering.test.ts",
]
PROBE = "test/highlighting-probe.test.ts"
CAP_PROBE = "test/dedup-cap-probe.test.ts"
SIBLINGS = [
    "test/golden-fixtures.test.ts", "test/reference.test.ts",
    "test/keyword-extractor-hooks.test.ts", "test/options-and-scoring.test.ts",
]


def copy_runner(dependencies, scratch):
    """Copy locally installed runtime dependencies. All Vite and npm caches stay local."""
    dependencies = dependencies.resolve()
    lock = json.loads((SOURCE / "package-lock.json").read_text())["packages"]
    pending = [dependencies / "vitest", dependencies / "esbuild"]
    visited = set()
    while pending:
        package = pending.pop()
        if package in visited:
            continue
        visited.add(package)
        relative = package.relative_to(dependencies.parent)
        metadata = json.loads((package / "package.json").read_text())
        assert lock[str(relative)]["version"] == metadata["version"], package
        target = scratch / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(package, target, ignore=shutil.ignore_patterns("node_modules"))
        for child in {**metadata.get("dependencies", {}), **metadata.get("optionalDependencies", {})}:
            for ancestor in (package, *package.parents):
                candidate = ancestor / "node_modules" / child
                if (candidate / "package.json").is_file():
                    pending.append(candidate)
                    break
                if ancestor == dependencies.parent:
                    break
    binary = scratch / "node_modules" / ".bin" / "vitest"
    binary.parent.mkdir()
    binary.symlink_to("../vitest/vitest.mjs")


def run_controls(scratch):
    for path in [*TESTS, *SIBLINGS, "README.md", "package.json", "vitest.config.ts", "tsconfig.json"]:
        (scratch / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE / path, scratch / path)
    shutil.copytree(SOURCE / "src", scratch / "src")
    shutil.copytree(SOURCE / "test/fixtures", scratch / "test/fixtures")
    shutil.copy2(HERE / "highlighting-probe.test.ts", scratch / PROBE)
    shutil.copy2(HERE / "dedup-cap-probe.test.ts", scratch / CAP_PROBE)
    env = dict(os.environ, CI="true", NO_COLOR="1", NODE_DISABLE_COMPILE_CACHE="1",
               npm_config_cache=str(scratch / ".npm"), npm_config_offline="true")
    env.pop("FORCE_COLOR", None)
    records = []

    def run(name, args):
        cmd = ["npm", "test", "--", *args]
        proc = subprocess.run(cmd, cwd=scratch, env=env, capture_output=True, text=True, timeout=50)
        records.append(dict(phase=name, cmd=cmd, status=proc.returncode,
                            output=proc.stdout + proc.stderr))
        print(name, proc.returncode, flush=True)

    highlight = scratch / "src/highlight.ts"
    original = highlight.read_text()
    extractor = scratch / "src/KeywordExtractor.ts"
    extract_original = extractor.read_text()
    run("unmodified-native", [*TESTS, *SIBLINGS])
    run("unmodified-probes", [PROBE])
    run("unmodified-cap", [CAP_PROBE])

    start = original.index("\n    .sort((left, right) => {", original.index("function normalizeKeywords("))
    end = original.index("    }))];", start) + len("    })")
    highlight.write_text(original[:start] + original[end:])
    run("priority-removed-native", TESTS[:2])
    run("priority-removed-short-first", [PROBE, "-t", "shorter keyword first"])

    comparator = ("\n    .sort((left, right) => "
                  "(right.split(/\\s+/).length - left.split(/\\s+/).length) || "
                  "(right.length - left.length))")
    highlight.write_text(original[:start] + comparator + original[end:])
    run("equivalent-comparator-native", TESTS[:2])
    run("equivalent-comparator-short-first", [PROBE, "-t", "shorter keyword first"])

    boundary = r"\\p{L}\\p{Nd}"
    assert original.count(boundary) == 2
    highlight.write_text(original.replace(boundary, r"\\p{L}\\p{M}\\p{Nd}"))
    run("combining-mark-repair", [*TESTS[:2], PROBE])

    highlight.write_text(original)
    comparison = "selected.normalizedKeyword) > this.config.dedupLim"
    assert extract_original.count(comparison) == 1
    extractor.write_text(extract_original.replace(comparison, comparison.replace(") >", ") >=")))
    run("dedup-equality-fault", ["test/dedup-boundaries.test.ts"])

    loop = "for (const candidate of scoredCandidateDetails)"
    assert extract_original.count(loop) == 1
    extractor.write_text(extract_original.replace(loop, "for (const candidate of scoredCandidateDetails.slice(0, this.config.top))"))
    run("premature-cap-native", ["test/dedup-boundaries.test.ts"])
    run("premature-cap-siblings", SIBLINGS)
    run("premature-cap-probe", [CAP_PROBE])
    return records


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="yaket-quality-") as tmp:
        scratch = Path(tmp)
        copy_runner(Path(sys.argv[1]), scratch)
        runs = run_controls(scratch)
        output = dict(node=subprocess.check_output(["node", "--version"], text=True).strip(),
                      vitest=json.loads((scratch / "node_modules/vitest/package.json").read_text())["version"],
                      cwd="temporary copy of the frozen source", runs=runs)
    (HERE / "observed.json").write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
