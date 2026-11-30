"""Replay the score-delta audit using only three verified files and Python stdlib."""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path


AUDIT = Path(__file__).resolve().parents[3]
SOURCE = AUDIT / "sources" / "anti-slop-writing"
FILES = ("scripts/score_delta.py", "tests/test_score_delta.py", "tests/_support.py")


def copy_source(target):
    for name in FILES:
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, path)


def run(root, args):
    print("$ python3 " + " ".join(args))
    result = subprocess.run(
        [sys.executable, *args],
        cwd=root,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        timeout=60,
    )
    print(result.stdout + result.stderr, end="")
    print("child exit", result.returncode)
    print()
    return result


def pairs(root, label, count, before, after, flags):
    # Write numeric tokens directly to preserve the specified decimal values.
    path = root / (label + ".jsonl")
    rows = [
        f'{{"id":"case-{i}","family":"family-{i}","split":"holdout",'
        f'"before":{before},"after":{after}}}\n'
        for i in range(count)
    ]
    path.write_text("".join(rows), encoding="utf-8")
    delta = Decimal(after) - Decimal(before)
    print(f"{label}: {count} separate families, {before} to {after}, exact delta {delta}")
    return run(
        root,
        ["scripts/score_delta.py", path.name, "--holdout-only", "--cluster-field", "family", *flags],
    )


def equivalence(root):
    # Every resample contains only copies of the same delta. Its interval is a point.
    for name, before, after in (
        ("upper-margin", "0.20", "0.25"),
        ("lower-margin", "0.25", "0.20"),
        ("shifted-upper-margin", "0.50", "0.55"),
        ("inside-margin", "0.20", "0.24"),
        ("outside-margin", "0.20", "0.26"),
        ("just-inside", "0.20", "0.24999"),
        ("just-outside", "0.20", "0.25001"),
    ):
        exact = Decimal(after) - Decimal(before)
        expected = "EQUIVALENT" if abs(exact) < Decimal("0.05") else "NOT SHOWN"
        print("Independent expectation for the equivalence label:", expected)
        print("Binary-float subtraction for comparison:", repr(float(after) - float(before)))
        pairs(root, name, 8, before, after, ["--sesoi", "0.05"])


def power(root):
    for label, count, flags in (
        ("five-default", 5, []),
        ("five-inspect-default", 5, ["--allow-small"]),
        ("five-alpha10", 5, ["--alpha", "0.10"]),
        ("five-inspect-alpha10", 5, ["--allow-small", "--alpha", "0.10"]),
        ("six-alpha10", 6, ["--alpha", "0.10"]),
    ):
        print(f"Exact two-sided sign-flip tail = 2/{2 ** count}")
        print("Runbook minimum of six independent units met:", count >= 6)
        pairs(root, label, count, "0.50", "0.75", flags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", nargs="?", default="all",
                        choices=["all", "suite", "equivalence", "power", "fault"])
    args = parser.parse_args()
    selected = args.selection
    print(f"Python {sys.version.split()[0]}; frozen source {SOURCE}")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory) / "clean"
        copy_source(root)
        suite = ["-m", "unittest", "discover", "-s", "tests", "-p", "test_score_delta.py", "-v"]
        if selected in ("all", "suite"):
            run(root, suite)
        if selected in ("all", "equivalence"):
            equivalence(root)
        if selected in ("all", "power"):
            power(root)
        if selected in ("all", "fault"):
            fault = Path(directory) / "six-counted-as-underpowered"
            copy_source(fault)
            scorer = fault / "scripts" / "score_delta.py"
            original = scorer.read_text(encoding="utf-8")
            guard = "if n_clusters < 6:"
            if original.count(guard) != 1:
                raise ValueError("Unexpected original six-unit guard")
            scorer.write_text(original.replace(guard, "if n_clusters <= 6:"), encoding="utf-8")
            print("Isolated source fault: count exactly six clusters as underpowered.")
            run(fault, suite + ["-k", "six_fact_pairs_can_pass_as_six_independent_units"])


if __name__ == "__main__":
    main()
