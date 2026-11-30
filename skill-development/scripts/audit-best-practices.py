#!/usr/bin/env python3
"""Audit repo/eval best practices for the testing-best-practices skill.

This checks package hygiene and declared eval validity practices. Input shape
belongs to the published schema and installation policy to its own checker.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent


def git_files() -> list[str]:
    try:
        out = subprocess.check_output(["git", "ls-files"], cwd=REPO, text=True)
    except Exception:
        return []
    return [line for line in out.splitlines() if line]


def check(name: str, ok: bool, detail: str, weight: int, rows: list[dict]) -> None:
    rows.append({"name": name, "ok": ok, "detail": detail, "weight": weight, "score": weight if ok else 0})


def main() -> int:
    rows: list[dict] = []
    files = git_files()

    # The declared package boundary has one owner, including working-tree
    # files. A second Git-only extension policy drifted from that contract.
    boundary = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "check_install_boundary.py")],
        cwd=REPO, text=True, capture_output=True, check=False,
    )
    check("installable skill boundary", boundary.returncode == 0,
          (boundary.stdout + boundary.stderr).strip(), 15, rows)

    generated = [p for p in files if "__pycache__" in p or p.endswith(".pyc") or p.startswith("skill-development/eval-runs/")]
    check("no tracked generated run/cache artifacts", not generated, f"tracked generated artifacts: {len(generated)}", 20, rows)

    suite = json.loads((ROOT / "evals" / "evals.json").read_text())
    evals = suite["evals"]
    missing_validity = [e["id"] for e in evals if not all(k in e.get("validity", {}) for k in ["claim", "warrant", "backing", "rebuttals"])]
    check("claim-based validity metadata", not missing_validity, f"missing validity: {missing_validity[:5]}", 15, rows)

    missing_health = [e["id"] for e in evals if not all(k in e.get("eval_health", {}) for k in ["difficulty", "saturation_status", "known_discriminates_versions", "last_reviewed"])]
    check("difficulty/saturation/discrimination metadata", not missing_health, f"missing eval_health: {missing_health[:5]}", 15, rows)

    hidden_hard = [e for e in evals if e.get("hidden") and e.get("eval_health", {}).get("difficulty") in {"hard", "adversarial"}]
    check("hidden hard/adversarial probes", len(hidden_hard) >= 5, f"hidden hard/adversarial probes: {len(hidden_hard)}", 10, rows)

    mini = sorted((ROOT / "evals" / "mini-repos").glob("*/manifest.json"))
    langs = {json.loads(p.read_text()).get("language") for p in mini}
    check("mutation-backed mini-repos", len(mini) >= 3 and {"javascript", "python", "go"}.issubset(langs), f"mini-repos: {len(mini)}, languages: {sorted(langs)}", 10, rows)

    schema = json.loads((ROOT / "evals" / "schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    schema_ok = Draft202012Validator(schema).is_valid(suite)
    check("schema covers eval metadata", schema_ok, "the suite must satisfy its published schema", 10, rows)

    ignore = (REPO / ".gitignore").read_text() if (REPO / ".gitignore").exists() else ""
    ignore_ok = all(token in ignore for token in ["__pycache__/", "*.pyc", "skill-development/eval-runs/"])
    check("generated-artifact ignore rules", ignore_ok, ".gitignore covers caches and eval-runs", 5, rows)

    # Preserve the selected historical over-application calibrations and their
    # actual guidance owners. This finite ledger does not require a new checker
    # for every lesson, paragraph or reference.
    section_probes = {
        ("references/differential-testing.md", "build a trivial shadow model"): "E41-hidden-trivial-fn-no-shadow-model",
        ("references/differential-testing.md", "Approximate, probabilistic"): "E40-hidden-exact-output-no-threshold",
        ("references/deterministic-time.md", "guardrails are non-negotiable"): "E46-hidden-testability-no-bypass",
        ("references/golden-file-testing.md", "Whole-state roundtrip digests"): "E49-hidden-digest-canonicalization",
        ("references/antipatterns.md", "Asserting through fault-masking code"): "E54-hidden-spec-clamp-not-masking",
        ("references/working-principles.md", "Reserve whole-state comparison for tests where breadth is the contract"): "E58-hidden-narrow-not-roundtrip",
        ("references/antipatterns.md", "Logic in tests / over-DRY test code"): "E63-hidden-damp-keeps-builders",
        ("references/mutation-testing.md", "no baseline, no schedule"): "E68-hidden-mutation-valid-recurring-lane",
        ("references/combinatorial-testing.md", "Known regressions are mandatory"): "E69-hidden-combinatorial-known-high-order-regression",
        ("references/gate-integrity.md", "Restraint: don't over-apply"): "E73-hidden-gated-lane-is-live",
    }
    by_id = {e["id"]: e for e in evals}
    unguarded = []
    for (rel, marker), probe_id in section_probes.items():
        ref = REPO / "testing-best-practices" / rel
        has_section = ref.exists() and marker in ref.read_text(encoding="utf-8")
        probe = by_id.get(probe_id, {})
        ok_one = (
            has_section
            and probe.get("hidden") is True
            and probe.get("eval_health", {}).get("difficulty") == "adversarial"
        )
        if not ok_one:
            unguarded.append(f"{rel}:{marker!r}->{probe_id}")
    check("registered adversarial calibration links", not unguarded, f"unresolved calibration links: {unguarded[:5]}", 10, rows)

    total = sum(r["weight"] for r in rows)
    score = sum(r["score"] for r in rows)
    result = {"score": score, "total": total, "percent": round(score / total * 100, 1), "checks": rows}
    print(json.dumps(result, indent=2))
    if score != total:
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
