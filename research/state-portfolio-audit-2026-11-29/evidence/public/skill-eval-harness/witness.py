"""Run from the pinned checkout with its normal Python dependencies available."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

REPO = Path.cwd()
sys.path.insert(0, str(REPO))
import skill_benchmark as sb

DEMO = REPO / "examples" / "demo-skill"
MANIFEST = DEMO / "evals" / "shared-benchmark.json"
PROVIDER = shlex.join([sys.executable, str(DEMO / "stub_runner.py")])
CASE = "c-adversarial"
VARIANT = "with_skill"


def cli(*args):
    return subprocess.run(
        [sys.executable, "-B", REPO / "skill_benchmark.py", *args],
        text=True, capture_output=True, check=True,
    )


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot_bundle(slot):
    files = {p.relative_to(slot).as_posix(): digest(p)
             for p in sorted(slot.rglob("*")) if p.is_file()}
    sidecars = {name: json.loads((slot / name).read_text())
                for name in ("metadata.json", "metrics.json", "events.json")}
    return files, sidecars


def observe(work):
    runs = work / "runs"
    dest = work / "grade.json"
    cli("grade", MANIFEST, "--runs", runs, "--out", dest)
    results = json.loads(dest.read_text())["results"]
    benchmark = work / "benchmark.json"
    cli("benchmark", MANIFEST, "--runs", runs, "--out", benchmark)
    junit = ElementTree.fromstring(cli("report", "--benchmark", benchmark, "--format", "junit").stdout)
    rows = {}
    for row in results:
        if row["case_id"] != CASE:
            continue
        base = Path(row["run_base"])
        meta = sb.read_metrics_base(base)
        relevant = [case for case in junit.iter("testcase")
                    if f".{CASE}." in case.attrib["classname"]
                    and f"/{row['variant']}/" in case.attrib["name"]]
        assert len(relevant) == 1
        failure = relevant[0].findtext("failure")
        rows[row["variant"]] = {
            "missing_output": row["missing_output"],
            "execution_valid": row["execution_valid"],
            "objective_pass_rate": row["objective_pass_rate"],
            "artifact_state": meta.get("artifact_set_state"),
            "artifact_error": meta.get("artifact_set_error"),
            "junit_failure": failure.replace(str(work) + "/", "") if failure else None,
            "answer_sha256": digest(base / "output.md") if (base / "output.md").exists() else None,
            "raw_trace_sha256": digest(base / "trace.jsonl") if (base / "trace.jsonl").exists() else None,
        }
    return rows


def runner_args(work):
    return ["run-codex", "--tasks", work / "tasks.jsonl", "--runs", work / "runs",
            "--codex-cmd", PROVIDER, "--timeout", "20"]


def interrupted_writer(work, slot):
    # Execute the real rename, then terminate this child at the inter-rename
    # boundary. Every on-disk publication operation still runs in production.
    real_replace = os.replace

    def replace_then_interrupt(src, dst):
        real_replace(src, dst)
        if Path(src) == slot and Path(dst).name.startswith(f".{slot.name}.artifact-backup-"):
            os._exit(86)

    os.replace = replace_then_interrupt
    sys.argv = ["skill-benchmark", *map(str, runner_args(work))]
    raise SystemExit(sb.main())


def run(trace_out):
    with tempfile.TemporaryDirectory(prefix="harness-state-audit-") as temp:
        work = Path(temp)
        cli("prepare", MANIFEST, "--split", "tune", "--out", work / "tasks.jsonl")
        cli(*runner_args(work))
        before = observe(work)
        assert before[VARIANT]["artifact_state"] == "complete"
        assert before[VARIANT]["execution_valid"] and not before[VARIANT]["missing_output"]
        assert before[VARIANT]["objective_pass_rate"] == 1.0
        assert before[VARIANT]["junit_failure"] is None
        slot = next(p.parent for p in (work / "runs" / CASE / VARIANT).rglob("trace.jsonl"))
        old_files, old_sidecars = snapshot_bundle(slot)
        import_run = cli("import-trace", "--source", "codex", "--trace", slot / "trace.jsonl",
                         "--run-dir", slot, "--write-metadata")
        current_files, current_sidecars = snapshot_bundle(slot)
        names = sorted(set(old_files) | set(current_files))
        changes = {name: {"before": old_files.get(name), "after": current_files.get(name)}
                   for name in names if old_files.get(name) != current_files.get(name)}
        sidecar_changes = {}
        for name, previous in old_sidecars.items():
            current = current_sidecars[name]
            sidecar_changes[name] = sorted(k for k in previous.keys() | current.keys()
                                           if k not in previous or k not in current or previous[k] != current[k])
        identity_fields = ("case_id", "variant", "run_number", "model", "answer_design_sha256",
                           "answer_task_sha256", "answer_instruction_sha256", "skill_tree_hash", "fixture_tree_hash")
        identity = {key: old_sidecars["metadata.json"][key] for key in identity_fields}
        assert all(current_sidecars["metadata.json"][k] == v for k, v in identity.items())
        assert old_files["artifact-commit.json"] == current_files["artifact-commit.json"]
        after_import = observe(work)
        assert before[VARIANT]["answer_sha256"] == after_import[VARIANT]["answer_sha256"]
        assert before[VARIANT]["raw_trace_sha256"] == after_import[VARIANT]["raw_trace_sha256"]
        assert after_import[VARIANT]["execution_valid"] is False
        assert after_import[VARIANT]["artifact_state"] == "incomplete"
        assert after_import[VARIANT]["junit_failure"].startswith("execution error (infra failure)")
        assert before["without_skill"] == after_import["without_skill"]

        cli(*runner_args(work))
        restored = observe(work)
        assert restored[VARIANT]["execution_valid"] and restored[VARIANT]["artifact_state"] == "complete"
        interrupt = subprocess.run(
            [sys.executable, "-B", __file__, "--interrupt", work, slot],
            text=True, capture_output=True,
        )
        assert interrupt.returncode == 86, (interrupt.returncode, interrupt.stderr)
        after_interrupt = observe(work)
        assert after_interrupt[VARIANT]["missing_output"] and not slot.exists()
        assert after_interrupt[VARIANT]["junit_failure"].startswith("missing output")
        assert not after_interrupt["without_skill"]["missing_output"]
        retained = {}
        for kind in ("backup", "stage"):
            siblings = list(slot.parent.glob(f".{slot.name}.artifact-{kind}-*"))
            assert len(siblings) == 1
            retained[kind] = {
                "artifact_commit_valid": sb.artifact_commit_valid(siblings[0]),
                "answer_sha256": digest(siblings[0] / "output.md"),
            }
            assert retained[kind]["artifact_commit_valid"]

        if trace_out:
            states = [(None, "published", before),
                      ("import_same_trace", "imported", after_import),
                      ("rerun", "republished", restored),
                      ("interrupt_after_backup_rename", "interrupted", after_interrupt)]
            steps = []
            for action, state, observation in states:
                fields = ("missing_output", "execution_valid", "artifact_state")
                step = {"state": state, "facts": {k: observation[VARIANT][k] for k in fields}}
                if action:
                    step["action"] = action
                steps.append(step)
            trace_out.write_text(json.dumps({
                "source": "Fresh CLI grade plus the production artifact reader at each phase",
                "steps": steps,
            }, indent=2) + "\n")
        print(json.dumps({
            "control": before,
            "import_exit": import_run.returncode,
            "import_changed_files": changes,
            "import_changed_top_level_fields": sidecar_changes,
            "stable_import_identity": identity,
            "unchanged_receipt_sha256": old_files["artifact-commit.json"],
            "after_import": after_import,
            "uninterrupted_rerun": restored,
            "interrupted_writer_exit": interrupt.returncode,
            "after_interruption": after_interrupt,
            "retained_directories_after_interruption": retained,
        }, indent=2))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--interrupt"]:
        interrupted_writer(Path(sys.argv[2]), Path(sys.argv[3]))
    run(Path(sys.argv[1]) if len(sys.argv) == 2 else None)
