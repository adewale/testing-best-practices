"""Replay the offline parser and display samples in a private temporary copy."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "sources" / "pi-dynamic-workflows"
CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "/tmp/pi-dynamic-workflows-audit-WSEiZjK3/node_modules"
)
PARSER = "accepts literal workflow metadata|accepts static template literals|requires name and description"
PHASE_GUARD = '    for (const phase of value.phases) {'
ADDITIONAL_GUARD = """
      for (const field of ["detail", "model"] as const) {
        if (phase[field] !== undefined && typeof phase[field] !== "string") {
          throw new Error("meta phase " + field + " must be a string");
        }
      }"""
DISPLAY_GUARD = "if (agents.length === 0 && snapshot.currentPhase !== phase) continue;"

def replace_once(source, before, after):
    assert source.count(before) == 1, before
    return source.replace(before, after)

def check(trial, env, label, arguments, expected):
    command = ["node", "--import", "tsx", "--test", "--test-reporter=spec", *arguments]
    print("\n" + label + "\n" + subprocess.list2cmdline(command), flush=True)
    result = subprocess.run(command, cwd=trial, env=env, timeout=60)
    print("observed exit", result.returncode, "expected", expected, flush=True)
    if result.returncode != expected:
        raise SystemExit("Unexpected result: " + label)

lock = json.loads((SOURCE / "package-lock.json").read_text())["packages"]
for name in ["tsx", "acorn", "@earendil-works/pi-coding-agent"]:
    installed = json.loads((CACHE / name / "package.json").read_text())["version"]
    assert installed == lock["node_modules/" + name]["version"]
    print(name, installed, flush=True)

with tempfile.TemporaryDirectory(prefix="pi-phase-audit-") as scratch:
    trial = Path(scratch)
    print("scratch", trial, "Node", subprocess.check_output(["node", "--version"], text=True).strip(), flush=True)
    for filename in ["package.json", "tsconfig.json"]:
        shutil.copy2(SOURCE / filename, trial / filename)
    shutil.copytree(SOURCE / "src", trial / "src")
    (trial / "tests").mkdir()
    for filename in ["workflow-parser.test.ts", "workflow-display.test.ts"]:
        shutil.copy2(SOURCE / "tests" / filename, trial / "tests" / filename)
    shutil.copy2(HERE / "phase-fields.test.ts", trial / "phase-fields.test.ts")
    shutil.copytree(CACHE, trial / "node_modules", symlinks=True)
    temp = trial / "tmp"
    temp.mkdir()
    env = dict(os.environ, TMPDIR=str(temp), TSX_DISABLE_CACHE="1", CI="true", npm_config_offline="true")
    parser = ["--test-name-pattern=" + PARSER, "tests/workflow-parser.test.ts"]
    oracle = ["phase-fields.test.ts"]
    display = ["tests/workflow-display.test.ts"]

    check(trial, env, "Pinned native parser sample", parser, 0)
    check(trial, env, "Pinned metadata contract", oracle, 1)
    workflow_path = trial / "src/workflow.ts"
    original = workflow_path.read_text()
    position = original.index(PHASE_GUARD)
    start, tail = original[:position], original[position:]
    marker = '        throw new Error("each meta phase must have a title string");\n      }'
    workflow_path.write_text(start + replace_once(tail, marker, marker + ADDITIONAL_GUARD))
    check(trial, env, "With scratch optional-field validation", oracle, 0)
    check(trial, env, "Native parser sample with scratch validation", parser, 0)
    workflow_path.write_text(original)
    assert workflow_path.read_bytes() == (SOURCE / "src/workflow.ts").read_bytes()

    check(trial, env, "Pinned native display suite", display, 0)
    display_path = trial / "src/display.ts"
    original = display_path.read_text()
    display_path.write_text(replace_once(original, DISPLAY_GUARD, "if (agents.length === 0) continue;"))
    check(trial, env, "Fault: hide the current empty phase", display, 1)
    replacement = "if (phase !== snapshot.currentPhase && agents.length === 0) continue;"
    display_path.write_text(replace_once(original, DISPLAY_GUARD, replacement))
    check(trial, env, "Allowed: reorder the pure guard conditions", display, 0)
    display_path.write_text(original)
    assert display_path.read_bytes() == (SOURCE / "src/display.ts").read_bytes()
