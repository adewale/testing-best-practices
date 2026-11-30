"""Replay the focused native suite and independent emitted-file controls without installs."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile


evidence = Path(__file__).resolve().parent
source = evidence.parents[2] / "sources/keyboardia/app"
dependency_cache = Path("/tmp/keyboardia-v2-app-deps/node_modules")
cases = [
    "src/audio/midiExport.test.ts",
    "src/audio/midiExport.dispatch.test.ts",
    "src/shared/midi-core.roundtrip.property.test.ts",
]
support = [
    "package.json", "vitest.config.ts", "src/audio/midiExport.ts",
    "src/audio/midiExport.types.ts", "src/audio/midiExport.worker.ts",
    "src/shared/constants.ts", "src/shared/instrument-classification.ts",
    "src/shared/pattern-expansion.ts", "src/shared/midi-core.ts",
    "src/test/setup-fast-check.ts", "src/test/fast-check-seed.ts",
]


def run(label, args, expected, app):
    print(f"\n[{label}] {' '.join(args)}", flush=True)
    proc = subprocess.run(args, cwd=app, env={**os.environ, "FC_SEED": "24301", "NO_COLOR": "1",
                                              "CI": "1", "NODE_DISABLE_COLORS": "1"},
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=75)
    print(proc.stdout, end="")
    print(f"observed_exit={proc.returncode}", flush=True)
    if proc.returncode != expected:
        raise RuntimeError(f"{label}: expected status {expected}, got {proc.returncode}")


def variant(original, before, after):
    assert original.count(before) == 1
    return original.replace(before, after)


with tempfile.TemporaryDirectory(prefix="test-quality-keyboardia-") as scratch:
    app = Path(scratch)
    for rel in cases + support:
        dest = app / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / rel, dest)
    shutil.copyfile(evidence / "read-midi.mjs", app / "read-midi.mjs")
    # Copy the existing runtime. Writes and Vite caches stay inside the disposable trial.
    subprocess.run(["cp", "-a", "--reflink=auto", str(dependency_cache), str(app / "node_modules")],
                   check=True)
    locked = json.loads((source / "package-lock.json").read_text())["packages"]
    for package in ["midi-writer-js", "vitest", "vite", "fast-check", "tsx"]:
        module = f"node_modules/{package}"
        version = json.loads((app / module / "package.json").read_text())["version"]
        assert version == locked[module]["version"]
        print(f"{package}={version}")
    assert (app / "node_modules/.bin/vitest").resolve().is_relative_to(app)
    native = ["npm", "run", "test:unit", "--", "--maxWorkers=1", *cases]
    inspect = ["node", "--import", "tsx", "read-midi.mjs"]
    core = app / "src/shared/midi-core.ts"
    clean = core.read_text()
    run("pinned-native", native, 0, app)
    run("pinned-program-routing", inspect + ["channels"], 1, app)
    run("pinned-drum", inspect + ["clap"], 0, app)
    core.write_text(variant(clean, "GM to 0-indexed MIDI\n          channel,",
                                "GM to 0-indexed MIDI\n          channel: channel - 1,"))
    run("corrected-writer-adapter", inspect + ["channels"], 0, app)
    run("corrected-reordered-synths", inspect + ["channels-reordered"], 0, app)
    run("corrected-native", native, 0, app)
    core.write_text(variant(clean, "  clap: 39,", "  clap: 38,"))
    run("wrong-clap-native", native, 0, app)
    run("wrong-clap-file", inspect + ["clap"], 1, app)
    clap_line = next(line for line in clean.splitlines() if line.startswith("  clap: 39,"))
    tom_line = next(line for line in clean.splitlines() if line.startswith("  tom: 45,"))
    core.write_text(variant(clean, f"{clap_line}\n{tom_line}", f"{tom_line}\n{clap_line}"))
    run("equivalent-clap-native", native, 0, app)
    run("equivalent-clap-file", inspect + ["clap"], 0, app)
    core.write_text(variant(clean, "  kick: 36,", "  kick: 38,"))
    run("wrong-kick-native", native, 1, app)
