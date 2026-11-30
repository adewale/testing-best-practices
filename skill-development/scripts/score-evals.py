#!/usr/bin/env python3
"""Validate eval suite shape and print taxonomy coverage.

This is not a prompt runner. The published JSON schema owns input shape;
this command adds fixture ownership and suite coverage checks.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from jsonschema import Draft202012Validator
from prompt_eval_registry import fixture_name, oracle_command, submission_files

SCHEMA = Path(__file__).resolve().parents[1] / "evals" / "schema.json"
MIN_TECHNIQUES = {
    "property-based",
    "deterministic-time",
    "vcr-recorded-fixture",
    "contract",
    "golden-snapshot",
    "characterization",
    "differential",
    "mutation",
    "doc-sync",
    "test-data-builder",
    "correctness-by-construction",
    "state-machine-audit",
}
MIN_LANG_PREFIXES = ["generic", "python", "typescript", "go", "rust", "unsupported"]
CORE_LANGUAGE_MIN_COUNTS = {
    "python": 2,
    "go": 2,
    "typescript": 2,
    "rust": 2,
}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def validate(data: dict, fixtures: Path) -> tuple[list[str], dict[str, Counter]]:
    schema = json.loads(SCHEMA.read_text())
    Draft202012Validator.check_schema(schema)
    errors = [f"{error.json_path}: {error.message}" for error in Draft202012Validator(schema).iter_errors(data)]
    if errors:
        return errors, {}
    evals = data["evals"]
    modes = set(schema["properties"]["evals"]["items"]["properties"]["mode"]["enum"])

    ids: set[str] = set()
    enrolled: set[str] = set()
    counters: dict[str, Counter] = defaultdict(Counter)
    for ev in evals:
        ev_id = ev["id"]
        if ev_id in ids:
            fail(errors, f"duplicate eval id: {ev_id}")
        ids.add(ev_id)
        try:
            submission_files(ev)
            name = fixture_name(ev)
            if name is not None:
                if name in enrolled:
                    fail(errors, f"{ev_id}: duplicate oracle_fixture {name}")
                enrolled.add(name)
                oracle_command(fixtures / name, ev_id)
        except (ValueError, OSError) as exc:
            fail(errors, f"{ev_id}: {exc}")
        tax = ev["taxonomy"]
        counters["language_framework"][tax["language_framework"]] += 1
        for key in ["techniques", "risk_classes", "failure_modes"]:
            counters[key].update(tax[key])
        counters["mode"][ev["mode"]] += 1
        counters["critical"]["critical" if ev["critical"] else "noncritical"] += 1

    for manifest in sorted(fixtures.glob("*/manifest.json")):
        if manifest.parent.name not in enrolled:
            fail(errors, f"fixture {manifest.parent.name} has no registry declaration")

    missing_modes = modes - set(counters["mode"])
    if missing_modes:
        fail(errors, f"missing mode coverage: {sorted(missing_modes)}")
    missing_techniques = MIN_TECHNIQUES - set(counters["techniques"])
    if missing_techniques:
        fail(errors, f"missing required technique coverage: {sorted(missing_techniques)}")
    langs = set(counters["language_framework"])
    missing_langs = [prefix for prefix in MIN_LANG_PREFIXES if not any(lang.startswith(prefix) for lang in langs)]
    if missing_langs:
        fail(errors, f"missing language/framework coverage: {missing_langs}")
    for prefix, minimum in CORE_LANGUAGE_MIN_COUNTS.items():
        count = sum(n for lang, n in counters["language_framework"].items() if lang.startswith(prefix))
        if count < minimum:
            fail(errors, f"core language {prefix!r} has {count} evals; expected at least {minimum}")
    for prefix in CORE_LANGUAGE_MIN_COUNTS:
        critical_count = sum(
            1
            for ev in evals
            if ev["critical"] and ev["taxonomy"]["language_framework"].startswith(prefix)
        )
        if critical_count < 1:
            fail(errors, f"core language {prefix!r} needs at least one critical eval")
    for ev in evals:
        if ev["critical"]:
            meas = ev["measurement"]
            if not meas["runtime_checks"] and not meas["static_checks"]:
                fail(errors, f"{ev['id']}: critical eval needs static or runtime measurement")
    return errors, counters


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evals", default="evals/evals.json")
    args = parser.parse_args()
    path = Path(args.evals)
    try:
        data = json.loads(path.read_text())
    except Exception as exc:
        print(f"ERROR: failed to read {path}: {exc}", file=sys.stderr)
        return 2
    errors, counters = validate(data, path.parent / "fixtures")
    print(f"evals: {len(data['evals']) if isinstance(data, dict) and isinstance(data.get('evals'), list) else 0}")
    for key in ["mode", "critical", "language_framework", "techniques", "risk_classes", "failure_modes"]:
        print(f"\n[{key}]")
        for item, count in sorted(counters.get(key, {}).items()):
            print(f"  {item}: {count}")
    if errors:
        print("\nVALIDATION FAILED", file=sys.stderr)
        for err in errors:
            print(f"- {err}", file=sys.stderr)
        return 1
    print("\nOK: eval suite shape and coverage checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
