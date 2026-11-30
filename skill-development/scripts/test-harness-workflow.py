#!/usr/bin/env python3
"""Deterministic smoke tests for focused v0.6 task preparation."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREPARE = ROOT / "skill-development/scripts/prepare-focused-harness.py"


def prepare(*args: str) -> list[dict]:
    with tempfile.TemporaryDirectory(prefix="tbp-harness-prepare-") as directory:
        output = Path(directory) / "tasks.jsonl"
        command = [sys.executable, str(PREPARE), "--out", str(output), *args]
        subprocess.run(command, cwd=ROOT, check=True, text=True, capture_output=True)
        return [json.loads(line) for line in output.read_text().splitlines()]


def main() -> int:
    paired = prepare(
        "--cases",
        "pos-mutation-recurring-lane-contract,pos-mutation-survivor-triage-cuefree",
        "--variants",
        "with_skill,without_skill",
    )
    assert len(paired) == 4
    assert Counter(row["variant"] for row in paired) == {"with_skill": 2, "without_skill": 2}
    assert {row["case_id"] for row in paired} == {
        "pos-mutation-recurring-lane-contract",
        "pos-mutation-survivor-triage-cuefree",
    }

    with tempfile.TemporaryDirectory(prefix="tbp-harness-ablations-") as directory:
        ablations = prepare(
            "--cases",
            "pos-api-contract-vcr,pos-cli-doc-sync,pos-parser-property",
            "--variants",
            "with_skill,ablations",
            "--include-ablations",
            "--ablation-dir",
            directory,
        )
    assert len(ablations) == 6
    assert Counter(row["variant"] for row in ablations) == {
        "with_skill": 3,
        "ablation:no-reference-matrix": 3,
    }
    assert all(
        row.get("ablation", {}).get("mode") == "materialized"
        for row in ablations
        if row["variant"].startswith("ablation:")
    )

    with tempfile.TemporaryDirectory(prefix="tbp-reference-ablation-") as directory:
        reference_rows = prepare(
            "--cases",
            "pos-tdd-microtactics-test-list,pos-fault-injection-error-paths,"
            "pos-concurrency-contract-pinning",
            "--variants", "with_skill,ablation:no-working-principles-reference",
            "--include-ablations", "--ablation-dir", directory,
        )
        assert Counter(row["variant"] for row in reference_rows) == {
            "with_skill": 3,
            "ablation:no-working-principles-reference": 3,
        }
        original = ROOT / "testing-best-practices"
        expected = {
            path.relative_to(original).as_posix(): path.read_bytes()
            for path in original.rglob("*") if path.is_file()
        }
        expected.pop("references/working-principles.md")
        for row in reference_rows:
            if not row["variant"].startswith("ablation:"):
                continue
            assert row["ablation"]["mode"] == "materialized"
            materialized = Path(row["skill_paths"][0]).parent
            actual = {
                path.relative_to(materialized).as_posix(): path.read_bytes()
                for path in materialized.rglob("*") if path.is_file()
            }
            assert actual == expected, "reference ablation changed other treatment inputs"

    with tempfile.TemporaryDirectory(prefix="tbp-harness-invalid-") as directory:
        invalid = subprocess.run(
            [
                sys.executable,
                str(PREPARE),
                "--out",
                str(Path(directory) / "tasks.jsonl"),
                "--cases",
                "not-a-real-case",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
    assert invalid.returncode != 0
    assert "unknown tune case IDs" in invalid.stderr

    print("OK: focused harness preparation filters cases and ablation fanout")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
