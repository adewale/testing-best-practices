"""Compare only common, pre-run packet contents. Treatment files are never opened."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
COMPARISON = Path("/workspace/test-quality-comparison-2026-11-30")
MANIFEST = COMPARISON / "neutral-packet-manifest.json"
MODULE = {"A": "allocation", "B": "catalog", "C": "pressnote"}
SHARED = {"TASK.md", "EXECUTION.md", "run-command.py"}


def main():
    document = json.loads(MANIFEST.read_bytes())
    rows = document["rows"]
    assert Counter(row["case"] for row in rows) == {"A": 3, "B": 3, "C": 3}
    assert len({row["trial_id"] for row in rows}) == len(rows)
    first_copy = {}
    data = {"manifest": str(MANIFEST), "manifest_sha256": sha256(MANIFEST.read_bytes()).hexdigest(), "command": [sys.executable, "-B", str(Path(__file__).resolve())], "opened_common_files": []}
    for row in rows:
        project = ROOT / "cases" / row["case"]
        module = MODULE[row["case"]]
        public = {"repo/README.md", f"repo/{module}.py", f"repo/tests/test_{module}.py"}
        packet = Path(row["packet"])
        assert packet == COMPARISON / "packets" / row["trial_id"]
        assert {f["path"] for f in row["common_files"]} == SHARED | public
        assert {p.relative_to(packet).as_posix() for p in (packet / "repo").rglob("*") if p.is_file()} == public
        for entry in row["common_files"]:
            name = entry["path"]
            path = packet / name
            assert path.is_file() and not path.is_symlink()
            payload = path.read_bytes()
            digest = sha256(payload).hexdigest()
            assert len(payload) == entry["bytes"] and digest == entry["sha256"], path
            key = (row["case"] if name in public else "all", name)
            assert first_copy.setdefault(key, payload) == payload, path
            if name in public:
                assert payload == (project / name.removeprefix("repo/")).read_bytes(), path
            if name == "TASK.md":
                assert payload == (ROOT / "protocol" / "TASK.md").read_bytes(), path
            data["opened_common_files"].append({"file": str(path), "sha256": digest, "size": len(payload)})
    controls_path = COMPARISON / "cost-helper-controls.json"
    controls = json.loads(controls_path.read_bytes())
    assert controls["source_sha256"] == sha256(first_copy["all", "run-command.py"]).hexdigest()
    statuses = {r["label"]: r["record"] for r in controls["rows"]}
    assert (statuses["completed-failure"]["exit_code"], statuses["completed-failure"]["wrapper_exit_code"]) == (7, 7)
    assert statuses["start-unavailable"]["exit_code"] is None and statuses["start-unavailable"]["start_error"] and statuses["start-unavailable"]["wrapper_exit_code"] == 127
    assert statuses["deadline"]["timed_out"] and statuses["deadline"]["wrapper_exit_code"] == 124
    data["cost_control_receipt"] = {"file": str(controls_path), "sha256": sha256(controls_path.read_bytes()).hexdigest(), "checked": sorted(statuses)}
    (HERE / "common-packet-check.json").write_text(json.dumps(data, indent=2) + "\n")
    print(f"{len(data['opened_common_files'])} common files verified across nine opaque packets, three per case. All three cost controls checked.")


if __name__ == "__main__":
    main()
