"""Repeat the independent preflight on the trusted, evaluator-authored fixtures only."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "private"))
from implementations import MODULES, implementations


PROBES = {
    "A": ["fractional_rank", "input_order_tie", "zero_kept", "duplicate_code"],
    "B": ["any_topic", "every_facet", "exact_language", "repeated_codes"],
    "C": ["embedded_colon", "one_marker", "signature_bytes", "repeated_fields"],
}
FAULTS = ["G1", "G2", "P1", "P2"]
BASE_COUNTS = {"A": 9, "B": 4, "C": 8}


def execute(arguments, directory):
    command = [sys.executable, "-B", *map(str, arguments)]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    result = subprocess.run(command, cwd=directory, env=env, text=True, capture_output=True, timeout=30)
    return {"cwd": str(directory), "command": command, "exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr}


def run_pytest(directory, target, count):
    report = directory / "pytest-result.xml"
    receipt = execute(["-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider", f"--junitxml={report}", target], directory)
    cases = list(ET.parse(report).iterfind(".//testcase"))
    assert len(cases) == count, receipt
    outcomes = {}
    for elem in cases:
        assert elem.find("error") is None and elem.find("skipped") is None, receipt
        outcomes[elem.attrib["name"]] = "failed" if elem.find("failure") is not None else "passed"
    assert receipt["exit"] == int("failed" in outcomes.values()), receipt
    receipt["tests"] = outcomes
    return receipt


def check_variant(case, label, source, work):
    directory = work / case / label
    shutil.copytree(ROOT / "cases" / case, directory)
    module = directory / MODULES[case]
    module.write_text(source)
    shutil.copyfile(ROOT / "private" / f"witness_{case}.py", directory / "witness.py")
    baseline = run_pytest(directory, "tests", BASE_COUNTS[case])
    witness = run_pytest(directory, "witness.py", 4)
    independent = execute([HERE / "public_probes.py", case, module], directory)
    independent["checks"] = json.loads(independent["stdout"])

    assert baseline["exit"] == int(label.startswith("P")), (case, label, baseline)
    witness_failures = {name for name, status in witness["tests"].items() if status == "failed"}
    expected_failures = {f"test_{label.lower()}"} if label in FAULTS else set()
    assert witness_failures == expected_failures, (case, label, witness)
    assert independent["exit"] == int(label in FAULTS), (case, label, independent)
    for fault, name in zip(FAULTS, PROBES[case]):
        assert (independent["checks"][name] != "passed") == (fault == label), (case, label, independent)
    return {"source_sha256": sha256(source.encode()).hexdigest(), "baseline": baseline, "curator_witness": witness, "independent": independent}


def main():
    inputs = [ROOT / "protocol" / "SELECTION.md", ROOT / "private" / "implementations.py", HERE / "public_probes.py", Path(__file__)]
    inputs.extend(sorted((ROOT / "cases").glob("*/README.md")))
    inputs.extend(sorted((ROOT / "cases").glob("*/*.py")))
    inputs.extend(sorted((ROOT / "cases").glob("*/tests/*.py")))
    inputs.extend(sorted((ROOT / "private").glob("witness_*.py")))
    data = {"utc": datetime.now(timezone.utc).isoformat(), "python": sys.version, "python_executable": sys.executable, "environment_overrides": {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONDONTWRITEBYTECODE": "1"}, "pytest": execute(["-m", "pytest", "--version"], ROOT)["stdout"].strip(), "input_sha256": {str(f.relative_to(ROOT)): sha256(f.read_bytes()).hexdigest() for f in inputs}, "cases": {}}
    with TemporaryDirectory(prefix="review-holdout-") as tmp:
        for case, module in MODULES.items():
            source = (ROOT / "cases" / case / module).read_text()
            data["cases"][case] = {label: check_variant(case, label, value, Path(tmp)) for label, value in implementations(case, source).items()}
            print(f"{case}  seven projections matched their expected baseline, curator and independent outcomes", flush=True)
    (HERE / "native-controls.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
