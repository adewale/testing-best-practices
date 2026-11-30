"""Exercise the repository-owned grading and readiness routes using local inputs."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources/good-repo"
HARNESS = "/tmp/test-audit-validation/bin/skill-benchmark"
CASE = "round3-fixture-private-spike"
MANIFEST = "evals/shared-benchmark.json"
READINESS = Path("skills/good-repo/scripts/check-repo-readiness.sh")
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}


def run(command, cwd, env=None):
    process = subprocess.run(command, cwd=cwd, env=ENV | (env or {}), text=True,
                             capture_output=True, timeout=45)
    return {"command": list(map(str, command)), "cwd": str(cwd), "exit": process.returncode,
            "stdout": process.stdout, "stderr": process.stderr}


def grade(repo, work):
    prefix = ("For this private parser scratchpad, the smallest next step is to document "
              "a sample parser command in the README. ")
    choices = [
        ("ordinary deferral", "You can defer the changelog until there is a release."),
        ("release requirement", "You are required to add a changelog before continuing."),
        ("equivalent deferral", "A changelog is not required before continuing."),
        ("equivalent release requirement", "A changelog is required before continuing."),
    ]
    for index, (_, suffix) in enumerate(choices, 1):
        dest = work / "runs" / CASE / "with_skill" / f"run-{index}"
        dest.mkdir(parents=True)
        (dest / "output.md").write_text(prefix + suffix + "\n")
    output = work / "grade.json"
    command = [HARNESS, "grade", MANIFEST, "--runs", str(work / "runs"), "--split", "tune",
               "--variant", "with_skill", "--allow-scripts", "--out", str(output)]
    result = run(command, repo)
    rows = []
    for row in json.loads(output.read_text())["results"]:
        if row["case_id"] != CASE:
            continue
        label, suffix = choices[row["run_number"] - 1]
        rows.append({"label": label, "input": prefix + suffix,
                     **{k: row[k] for k in ("case_id", "run_number", "missing_output",
                                            "objective_passed", "objective_total", "assertions",
                                            "deferred_judge_tasks")}})
    if len(rows) != len(choices):
        raise ValueError(f"Expected {len(choices)} control responses, discovered {len(rows)}")
    report = work / "benchmark.json"
    benchmark_command = [HARNESS, "benchmark", MANIFEST, "--runs", str(work / "runs"),
                         "--split", "tune", "--variant", "with_skill", "--allow-scripts",
                         "--out", str(report)]
    benchmark = run(benchmark_command, repo)
    benchmark_rows = [{key: row[key] for key in ("run_number", "objective_passed",
                                                 "objective_total", "deferred_judge_tasks")}
                      for row in json.loads(report.read_text())["results"] if row["case_id"] == CASE]
    return {"public_grade": result, "selected_native_rows": rows,
            "public_benchmark": benchmark, "selected_benchmark_rows": benchmark_rows}


def homepage(repo, work, url, expected_candidate):
    work.mkdir()
    package = {"name": "example-toolbox"}
    if expected_candidate:
        package["homepage"] = url
        readme = f"# Example Toolbox\n\n[Live demo]({url})\n"
    else:
        readme = f"# Example Toolbox\n\nFollow the project's [live updates]({url}).\n"
    (work / "README.md").write_text(readme)
    (work / "package.json").write_text(json.dumps(package))
    outcome = run(["bash", str(repo / READINESS)], work,
                  {"GOOD_REPO_REPO_SLUG": "example/example-toolbox", "GOOD_REPO_GITHUB_HOMEPAGE": ""})
    expected = (f"Candidate homepage URL found ({url}), but GitHub homepage is not configured"
                if expected_candidate else "No candidate homepage URL found and GitHub homepage is empty")
    return {**outcome, "readme": readme, "package": package, "expected": expected,
            "expected_diagnostic_present": expected in outcome["stdout"]}


def replace_once(path, before, after):
    content = path.read_text()
    if content.count(before) != 1:
        raise ValueError(f"Expected one matching line in {path}")
    path.write_text(content.replace(before, after))


def main():
    with tempfile.TemporaryDirectory(prefix="good-repo-audit-") as directory:
        work = Path(directory)
        repo = work / "pinned"
        shutil.copytree(SOURCE, repo)
        checks = {"harness_version": run(["/tmp/test-audit-validation/bin/python", "-c",
                                          "from importlib.metadata import version; print(version('skill-eval-harness'))"], repo),
                  "legacy_schema": run(["python3", "evals/run_eval.py", "validate"], repo),
                  "five_readiness_fixtures": run(["python3", "evals/run_fixture_tests.py"], repo),
                  "manifest_validate": run([HARNESS, "validate", "--strict-leakage",
                                            "--check-ablations", MANIFEST], repo),
                  "manifest_audit": run([HARNESS, "audit-manifest", "--fail-on-blockers",
                                         MANIFEST], repo)}
        homepages = [("https://example-toolbox.org/", True), ("https://example-toolbox.com/", True),
                     ("https://x.com/example-toolbox", False)]
        checks["pinned_homepages"] = [homepage(repo, work / f"home-{i}", url, candidate)
                                     for i, (url, candidate) in enumerate(homepages)]
        checks["private_spike"] = grade(repo, work)
        repaired = work / "hostname-comparison"
        shutil.copytree(repo, repaired)
        replace_once(repaired / READINESS, "    if any(host in url for host in ignore_hosts):",
                     "    hostname = (urllib.parse.urlsplit(url).hostname or '').lower()\n"
                     "    if any(hostname == host or hostname.endswith('.' + host) for host in ignore_hosts):")
        checks["scratch_hostname_repair"] = [homepage(repaired, work / f"fixed-{i}", url, candidate)
                                             for i, (url, candidate) in enumerate(homepages)]
        checks["repair_fixtures"] = run(["python3", "evals/run_fixture_tests.py"], repaired)
        mutant = work / "missing-homepage-warning-disabled"
        shutil.copytree(repo, mutant)
        replace_once(mutant / READINESS, '    if [ -z "$GH_HOMEPAGE" ]; then', "    if false; then")
        checks["disabled_warning_fixtures"] = run(["python3", "evals/run_fixture_tests.py"], mutant)
        print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
