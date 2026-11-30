"""Check independent candidate-directory and judge-prompt observations from check-candidate-input.py."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


root = Path(sys.argv[1]).resolve()
evidence = Path(__file__).resolve().parent
runs = json.loads((evidence / "candidate-input-observed.json").read_text())
scope = "E70 and E75, their bundled single-file good samples, valid requested judge, one CLI invocation"
model = {
    "machine": "deliver submitted files for grading", "scope": scope, "initial": [],
    "states": {}, "transitions": [],
    "invariants": {"DeliveredRegisteredSubmission": {"when": {"phase": "returned"},
                                                       "require": {"delivered": {"field": "submitted"}}}},
}
traces = []
for row, registered in [(runs[0], ["ci.yml"]), (runs[2], ["report.md"])]:
    case = row["eval"].split("-", 1)[0]
    start, end = f"{case} received", f"{case} returned"
    before = {"phase": "received"}
    model["initial"].append(start)
    model["states"][start] = before
    model["states"][end] = {"phase": "returned", "submitted": registered, "delivered": registered}
    model["transitions"].append({"from": start, "action": "score requested", "to": end,
                                 "source": "skill-development/scripts/run-prompt-evals.py:143-159,187-189"})
    observed = {"phase": "returned", "submitted": row["submitted_files_on_disk"],
                "delivered": row["candidate_headers_in_judge_input"]}
    traces.append({"source": f"{case} candidate directory and CLI judge transcript",
                   "steps": [{"state": start, "facts": before}, {"action": "score requested", "state": end, "facts": observed}]})

with tempfile.TemporaryDirectory() as directory:
    scratch = Path(directory)
    map_path = scratch / "map.json"
    map_path.write_text(json.dumps(model))
    cmd = [sys.executable, str(root / "testing-best-practices/scripts/check-state-map.py"), str(map_path)]
    for i, trace in enumerate(traces):
        path = scratch / f"trace-{i}.json"
        path.write_text(json.dumps(trace))
        cmd.extend(["--trace", str(path)])
    proc = subprocess.run(cmd, cwd=scratch, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                          text=True, capture_output=True)
    report = json.loads(proc.stdout)
    assert proc.returncode == 1 and report["model"]["findings"] == []
    assert {issue["kind"] for issue in report["traces"][0]["findings"]} == {"observation-mismatch", "invariant-violation"}
    assert report["traces"][1]["findings"] == []
    for trace in report["traces"]:
        trace.pop("file")
    print(json.dumps({"cli_exit": proc.returncode, **report}, indent=2))
