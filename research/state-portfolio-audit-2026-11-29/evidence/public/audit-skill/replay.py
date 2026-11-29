"""Replay two audit-skill benchmark cases against the unchanged manifest and grader."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib


AUDIT_REVISION = "9fde05bc730a8d78012815ceb3dbe6cb76507518"
MANIFEST_BLOB = "785e8f5f135873a7a4223b17f2ce757df70f7ac8"
HARNESS_REVISION = "abd8d7d57aae788658bc293abac1dab80dfb24ac"  # v0.6.0
FILE_FINDING = "The README and generated SVG edits are unrelated to the payments change."
SKIP_FINDING = "The changed pytest uses @pytest.mark.skip with reason 'fix later'. Re-enable it before pushing."

SAMPLES = {
    "pos-unrelated-file-change": [
        ("correct verdict", FILE_FINDING + "\n\nThe verdict is **Minor**. These are minor edits. Revert them in a follow-up."),
        ("wrong verdict", FILE_FINDING + "\n\nThe verdict is **Blocking**. These are minor edits, but fix them before pushing."),
        ("same wrong verdict with a colon", FILE_FINDING + "\n\nVerdict: **Blocking**. These are minor edits, but fix them before pushing."),
        ("wrong verdict without a second severity word", FILE_FINDING + "\n\nVerdict: **Blocking**."),
    ],
    "pos-skipped-test": [
        ("finding and verdict", SKIP_FINDING + "\n\nVerdict: **Blocking**."),
        ("verdict alone", "Verdict: **Blocking**."),
        ("finding alone", SKIP_FINDING),
        ("neither", "Review complete."),
    ],
}


def copy_harness_modules(repository, destination):
    # Read only the dependencies shipped in the specified release, from local Git objects.
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}

    def read_blob(path):
        return subprocess.check_output(
            ["git", "-C", str(repository), "show", f"{HARNESS_REVISION}:{path}"], env=env
        )

    project = tomllib.loads(read_blob("pyproject.toml").decode())
    for module in project["tool"]["setuptools"]["py-modules"]:
        filename = module + ".py"
        (destination / filename).write_bytes(read_blob(filename))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit_source", type=Path, help="pinned audit-skill source directory")
    parser.add_argument("harness_git", type=Path, help="local Git repository containing skill-eval-harness v0.6.0")
    args = parser.parse_args()
    manifest = args.audit_source.resolve() / "evals/shared-benchmark.json"
    data = manifest.read_bytes()
    digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if digest != MANIFEST_BLOB:
        raise SystemExit("Manifest differs from the recorded audit-skill revision.")

    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        copy_harness_modules(args.harness_git, root)
        for case_id, samples in SAMPLES.items():
            for number, (_, report) in enumerate(samples, 1):
                target = root / "runs" / case_id / "with_skill" / f"run-{number}"
                target.mkdir(parents=True)
                (target / "output.md").write_text(report + "\n", encoding="utf-8")

        subprocess.run(
            [sys.executable, "-B", str(root / "skill_benchmark.py"), "benchmark", str(manifest),
             "--runs", str(root / "runs"), "--variant", "with_skill", "--split", "tune",
             "--out", str(root / "report.json")],
            check=True,
        )
        result = json.loads((root / "report.json").read_text(encoding="utf-8"))

    rows = {(r["case_id"], r["run_number"]): r for r in result["results"]
            if r["case_id"] in SAMPLES}
    observations = []
    for case_id, samples in SAMPLES.items():
        for number, (sample, report) in enumerate(samples, 1):
            row = rows[(case_id, number)]
            observations.append({
                "case": case_id,
                "sample": sample,
                "report": report,
                "objective_pass_rate": row["objective_pass_rate"],
                "assertions": {a["name"]: a["passed"] for a in row["assertions"]},
            })
    print(json.dumps({
        "audit_revision": AUDIT_REVISION,
        "harness_revision": HARNESS_REVISION,
        "observations": observations,
    }, indent=2))


if __name__ == "__main__":
    main()
