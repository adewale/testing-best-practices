#!/usr/bin/env python3
"""Replay the eight recorded commands in disposable, clean Mermaid worktrees."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

PACKET = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["before", "after"])
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new output directory; existing evidence is never overwritten")
    args = parser.parse_args()
    candidate, base = args.candidate.resolve(), args.base.resolve()
    if candidate == base:
        parser.error("candidate and base must be separate worktrees")
    for root in [candidate, base]:
        status = subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], cwd=root, text=True)
        if status:
            parser.error(f"use a clean disposable worktree: {root}")
    # The retained script writes beside itself. Place the adapted copy only in
    # this new run's output directory, keeping original receipts immutable.
    try:
        args.output.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("use a new output directory; retained evidence cannot be overwritten")
    (args.output / "replay-context.json").write_text(json.dumps({
        "phase": args.phase, "candidate": str(candidate), "base": str(base),
        "python": sys.version, "bun": subprocess.check_output(["bun", "--version"], text=True).strip(),
    }, indent=2) + "\n")
    original = (PACKET / "evidence/controls.py").read_text()
    marker = "OLD=pathlib.Path('/workspace/pr623-dual-audit-2026-11-28')"
    if original.count(marker) != 1:
        raise ValueError("the retained replay input binding changed")
    adapted = original.replace(marker, f"OLD=pathlib.Path({str(PACKET / 'replay-inputs')!r})")
    adapted = "\n".join("ENV=dict(os.environ, AGENTIC_MERMAID_SCENE_ASSERTIONS='0')" if line.startswith("ENV=") else line
                        for line in adapted.splitlines()) + "\n"
    script = args.output / "controls.py"
    script.write_text(adapted)
    process = subprocess.run([sys.executable, str(script.resolve()), args.phase, str(candidate), str(base)],
                             cwd=candidate, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, check=False)
    if process.returncode:
        return process.returncode
    rows = json.loads((args.output / f"{args.phase}-commands.json").read_text())
    repaired = args.phase == "after"
    expected = {**dict.fromkeys(["minrun", "stub", "note"], 0 if repaired else 1),
                "invalid-cohort": 2 if repaired else 0,
                **dict.fromkeys(["paint_budget_fault", "edge_bounds_fault", "repeated_pie_fault"], 1 if repaired else 0),
                "clean": 0}
    if len(rows) != len(expected) or {row["label"] for row in rows} != expected.keys():
        raise ValueError("incomplete or duplicated replay commands")
    for row in rows:
        if row["exit"] != expected[row["label"]]:
            raise ValueError(f"unexpected outcome: {row}")
        if row["label"].endswith("_fault") and bool(row["counts"]["broken"]) != repaired:
            raise ValueError(f"wrong fault verdict: {row}")
        if row["label"] == "clean" and (row["counts"]["broken"] or row["counts"]["regressed"] or not row["counts"]["unchanged"]):
            raise ValueError(f"clean control did not preserve behavior: {row}")
    print("All eight expected process outcomes and gate decisions matched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
