"""Exercise stream_r2_body with a local ReadableStream in three independent copies."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources/cfboundary"
REVISION = "d3d62fff0b2157886d6e96d4042b3c4ee72e7b90"
CACHED_ENV = Path("/tmp/cfboundary-audit-op244mkb")
PYTHON = CACHED_ENV / "venv/bin/python"
NODE_MODULES = CACHED_ENV / "src/tests/pyodide/node_modules"
PYTEST_FILES = (
    "tests/test_conversion_edges.py",
    "tests/test_core.py",
    "tests/test_fake_fidelity.py",
    "tests/test_ffi_matrix.py",
    "tests/test_optional_imports.py",
    "tests/test_runtime_config.py",
    "tests/test_surface_polish.py",
)
FILES = (
    "pyproject.toml",
    "cfboundary/__init__.py",
    "cfboundary/ffi/__init__.py",
    "cfboundary/ffi/core.py",
    "cfboundary/testing/__init__.py",
    "cfboundary/testing/fakes.py",
    "tests/conftest.py",
    "tests/pyodide/package.json",
    "tests/pyodide/package-lock.json",
    "tests/pyodide/real_runtime_checks.py",
    "tests/pyodide/run_real_pyodide.test.mjs",
    *PYTEST_FILES,
)

PROBE = '''

async def check_stream_r2_body_releases_after_explicit_close() -> None:
    body = _js(
        "new ReadableStream({start(c) {"
        " c.enqueue(new Uint8Array([65]));"
        " c.enqueue(new Uint8Array([66]));"
        " c.close(); }})"
    )
    iterator = stream_r2_body(SimpleNamespace(body=body))
    first = await anext(iterator)
    assert first == b"A"
    locked_before = body.locked
    await iterator.aclose()
    print(f"first={first!r} locked_before_close={locked_before} locked_after_close={body.locked}")
    assert not body.locked, "explicit aclose left the ReadableStream locked"
    next_reader = body.getReader()
    next_reader.releaseLock()
'''


def copy_sources(trial):
    tree = json.loads((ROOT / "trees/cfboundary.json").read_text())
    assert tree["sha"] == REVISION and not tree.get("truncated")
    blobs = {item["path"]: item["sha"] for item in tree["tree"] if item["type"] == "blob"}
    for relative in FILES:
        data = (SOURCE / relative).read_bytes()
        digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        assert digest == blobs[relative], relative
        destination = trial / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    modules = trial / "tests/pyodide/node_modules"
    shutil.copytree(NODE_MODULES, modules)
    package = json.loads((modules / "pyodide/package.json").read_text())
    assert package["version"] == "0.28.3"


def apply_variant(trial, scenario):
    if scenario == "baseline":
        return
    core = trial / "cfboundary/ffi/core.py"
    prefix, marker, function = core.read_text().partition("async def stream_r2_body(")
    assert marker
    original = "        finally:\n            reader.releaseLock()\n"
    assert function.count(original) == 1
    if scenario == "fault":
        replacement = (
            "        except Exception:\n"
            "            reader.releaseLock()\n"
            "            raise\n"
            "        else:\n"
            "            reader.releaseLock()\n"
        )
        function = function.replace(original, replacement)
    else:
        prefix = prefix.replace("from importlib import import_module", "from contextlib import ExitStack\nfrom importlib import import_module")
        setup = "        reader = body.getReader()\n        try:\n"
        assert function.count(setup) == 1
        function = function.replace(setup, "        reader = body.getReader()\n        with ExitStack() as cleanup:\n            cleanup.callback(reader.releaseLock)\n")
        function = function.replace(original, "")
    core.write_text(prefix + marker + function)


def run(trial, command, expected, env):
    command = [str(arg) for arg in command]
    print(f"$ {shlex.join(command)}", flush=True)
    result = subprocess.run(command, cwd=trial, env=env, stderr=subprocess.STDOUT, timeout=90)
    print(f"observed exit={result.returncode}; expected exit={expected}", flush=True)
    if result.returncode != expected:
        raise SystemExit(2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", choices=("baseline", "fault", "allowed"))
    scenario = parser.parse_args().scenario
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.pop("CFBOUNDARY_E2E_BASE_URL", None)
    env.update(PYTHONDONTWRITEBYTECODE="1", npm_config_offline="true", npm_config_update_notifier="false")
    with tempfile.TemporaryDirectory(prefix=f"cfboundary-{scenario}-") as directory:
        trial = Path(directory)
        copy_sources(trial)
        apply_variant(trial, scenario)
        print(f"scenario={scenario}; source={REVISION}; private working directory={trial}", flush=True)
        run(trial, [PYTHON, "-c", "import cfboundary,sys,pytest,hypothesis,coverage; from pathlib import Path; assert Path(cfboundary.__file__).resolve().is_relative_to(Path.cwd()); print(sys.version,pytest.__version__,hypothesis.__version__,coverage.__version__)"], 0, env)
        run(trial, ["node", "--version"], 0, env)
        run(trial, [PYTHON, "-m", "pytest", "-q", "--cov=cfboundary", "--cov-branch", "--cov-report=term-missing", "--cov-fail-under=100", *PYTEST_FILES], 0, env)
        run(trial, ["npm", "test", "--prefix", "tests/pyodide"], 0, env)
        with (trial / "tests/pyodide/real_runtime_checks.py").open("a") as checks:
            checks.write(PROBE)
        run(trial, ["node", "--test", "--test-name-pattern=check_stream_r2_body_releases_after_explicit_close", "tests/pyodide/run_real_pyodide.test.mjs"], 1 if scenario == "fault" else 0, env)


if __name__ == "__main__":
    main()
