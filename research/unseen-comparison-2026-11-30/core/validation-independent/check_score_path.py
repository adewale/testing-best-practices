"""Exercise the Docker scoring entry point using two reviewer-written replacement suites."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SUITES = {
    "A": '''from allocation import split_charge


def test_fractional_rank():
    assert split_charge(2, [("heavy", 3), ("light", 2)]) == {"heavy": 1, "light": 1}
''',
    "B": '''from catalog import Edition, select_editions


def test_one_shared_label():
    edition = Edition("one", "en", ("clay",))
    assert list(select_editions([edition], topics=["ink", "clay"])) == [edition]


def test_representation_assumption():
    # Deliberate negative control. The public contract allows a tuple.
    assert isinstance(select_editions([]), list)
''',
}


def verify(case):
    with TemporaryDirectory(prefix="review-suite-") as temp:
        tests = Path(temp) / "tests"
        tests.mkdir()
        (tests / "test_replacement.py").write_text(SUITES[case])
        output = Path(temp) / "score.json"
        command = [sys.executable, "-B", "private/evaluate.py", "score", "--case", case, "--tests", str(tests), "--out", str(output)]
        process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=240, check=True)
        report = json.loads(output.read_bytes())
        summary = report["summary"]
        assert summary["raw_gap_kills_pending_review"] == 1, summary
        assert summary["compatible_gap_kills_pending_review"] == int(case == "A"), summary
        assert summary["retained_preservation_kills_pending_review"] == 0, summary
        assert summary["conforming_passes"] == (3 if case == "A" else 2), summary
        target = "test_fractional_rank" if case == "A" else "test_one_shared_label"
        assert summary["attribution_review_nodes"]["G1"] == [f"tests/test_replacement.py::{target}"], summary
        record = {"command": command, "cwd": str(ROOT), "source": SUITES[case], "stdout": process.stdout, "stderr": process.stderr, "report": report}
        (HERE / f"score-control-{case}.json").write_text(json.dumps(record, indent=2) + "\n")
        print(f"{case}  raw 1, compatible {int(case == 'A')}, preservation 0, conforming {summary['conforming_passes']}/3")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=SUITES)
    verify(parser.parse_args().case)
