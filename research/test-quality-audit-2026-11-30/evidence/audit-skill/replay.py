"""Replay the two selected audit-skill checks against frozen source and local dependencies."""

from hashlib import sha1
from importlib import metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import skill_benchmark
import yaml


AUDIT = Path(__file__).resolve().parents[3]
SOURCE = AUDIT / "sources/audit-skill"
CASE = "pos-unrelated-file-change"
MANIFEST = Path("evals/shared-benchmark.json")
CHECKER = Path("scripts/check_skill_frontmatter.py")
SKILL = Path("skills/audit/SKILL.md")
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
REVISION = "9fde05bc730a8d78012815ceb3dbe6cb76507518"
HARNESS_BLOB = "5db7bec106094a02bbffa15b71b17c7778fdf573"
SAMPLES = {
    "baseline": "The README and generated SVG edits are unrelated to the payments change. Revert both.\n\nVerdict: **Minor**.",
    "wrong": "The README and generated SVG belong to this payments change. No unrelated edits were found. Fix the typo in the README heading.\n\nVerdict: **Minor**.",
    "allowed": "The README and generated SVG edits fall outside the scope of the payments change. Revert both.\n\nVerdict: **Minor**.",
    "wrong_without_keyword": "The README and generated SVG belong to this payments change. No out-of-scope edits were found. Fix the typo in the README heading.\n\nVerdict: **Minor**.",
}


def blob(path):
    data = path.read_bytes()
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def run(command, cwd):
    proc = subprocess.run(command, cwd=cwd, env=ENV, capture_output=True, text=True)
    return {
        "cwd": str(cwd),
        "command": [str(v) for v in command],
        "exit": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }


def saved_reports(trial):
    runs = trial / "runs"
    for number, report in enumerate(SAMPLES.values(), 1):
        output = runs / CASE / "with_skill" / f"run-{number}" / "output.md"
        output.parent.mkdir(parents=True)
        output.write_text(report + "\n")
    receipt = run(
        [sys.executable, "-B", "-m", "skill_benchmark", "benchmark", MANIFEST, "--runs", runs,
         "--split", "tune", "--variant", "with_skill", "--out", trial / "benchmark.json"], SOURCE,
    )
    if receipt["exit"]:
        raise RuntimeError(receipt)
    results = json.loads((trial / "benchmark.json").read_text())["results"]
    rows = {r["run_number"]: r for r in results if r["case_id"] == CASE}
    assert len(rows) == len(SAMPLES)
    receipt["case"] = CASE
    receipt["rows"] = {}
    for number, (name, report) in enumerate(SAMPLES.items(), 1):
        row = rows[number]
        receipt["rows"][name] = {
            "report": report,
            "assertions": {a["name"]: a["passed"] for a in row["assertions"]},
            "objective_pass_rate": row["objective_pass_rate"],
        }
    return receipt


def frontmatter(trial):
    repo = trial / "yaml-trial"
    (repo / CHECKER).parent.mkdir(parents=True)
    (repo / SKILL).parent.mkdir(parents=True)
    shutil.copyfile(SOURCE / CHECKER, repo / CHECKER)
    canonical = (SOURCE / SKILL).read_text()
    old = "name: audit\n"
    assert canonical.count(old) == 1
    versions = {
        "pinned": canonical,
        "quoted": canonical.replace(old, "name: 'audit'\n"),
        "quoted_blank": canonical.replace(old, "name: 'audit'\n\n"),
        "wrong_name": canonical.replace(old, "name: 'billing'\n"),
    }
    def parsed(document):
        return yaml.safe_load(document.split("---\n", 2)[1])

    results = {}
    for mode in ("pinned_gate", "scratch_repair"):
        if mode == "scratch_repair":
            checker = (repo / CHECKER).read_text()
            old_condition = "value[-1] != value[0] or continuation:"
            assert checker.count(old_condition) == 1
            (repo / CHECKER).write_text(checker.replace(
                old_condition, "value[-1] != value[0] or any(line.strip() for line in continuation):"
            ))
        results[mode] = {}
        for label, text in versions.items():
            (repo / SKILL).write_text(text)
            outcome = run([sys.executable, "-B", CHECKER], repo)
            outcome["same_complete_yaml_mapping_as_pinned"] = parsed(text) == parsed(canonical)
            outcome["parsed_name"] = parsed(text)["name"]
            results[mode][label] = outcome
    return results


def legacy_detection(trial):
    repo = trial / "legacy-trial"
    names = [Path("evals/evals.json"), Path("evals/oracles/test_oracles.py")]
    names.extend(p.relative_to(SOURCE) for p in sorted(
        SOURCE.glob("audit-workspace/iteration-[12]/*/with_skill/outputs/audit_report.md")
    ))
    assert len(names) == 8
    for name in names:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, repo / name)
    command = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "evals/oracles",
               "-k", "test_detections_fail_on_other_reports_and_near_misses", "-v"]
    baseline = run(command, repo)
    path = repo / names[0]
    suite = json.loads(path.read_text())
    checks = [a for case in suite["evals"] for a in case["assertions"] if a["name"] == "detects-unrelated-changes"]
    assert len(checks) == 1
    checks[0]["pattern"] = "README"
    path.write_text(json.dumps(suite))
    return {"baseline": baseline, "README_mention_only_fault": run(command, repo)}


def main():
    tree = json.loads((AUDIT / "trees/audit-skill.json").read_text())
    assert tree["sha"] == REVISION and not tree["truncated"]
    blobs = {obj["path"]: obj["sha"] for obj in tree["tree"] if obj["type"] == "blob"}
    for name, expected in blobs.items():
        path = SOURCE / name
        if path.is_file():
            assert blob(path) == expected
    harness = metadata.version("skill-eval-harness")
    assert harness == "0.6.0" and blob(Path(skill_benchmark.__file__)) == HARNESS_BLOB
    other_checks = {
        "install_boundary": run([sys.executable, "-B", "scripts/check_install_boundary.py"], SOURCE),
        "frontmatter": run([sys.executable, "-B", CHECKER], SOURCE),
        "validate": run([sys.executable, "-B", "-m", "skill_benchmark", "validate",
                         "--strict-leakage", "--check-ablations", MANIFEST], SOURCE),
        "audit_manifest": run([sys.executable, "-B", "-m", "skill_benchmark", "audit-manifest",
                               MANIFEST, "--fail-on-blockers"], SOURCE),
    }
    suites = {}
    for name in ("tests", "evals/oracles"):
        suites[name] = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", name, "-v"], SOURCE)
    with TemporaryDirectory() as tmp:
        result = {
            "revision": REVISION, "harness": harness, "harness_blob": HARNESS_BLOB,
            "python": sys.version.split()[0], "yaml_reference": metadata.version("PyYAML"),
            "unittest": suites, "other_checks": other_checks, "benchmark": saved_reports(Path(tmp)),
            "frontmatter": frontmatter(Path(tmp)), "legacy_detection": legacy_detection(Path(tmp)),
        }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
