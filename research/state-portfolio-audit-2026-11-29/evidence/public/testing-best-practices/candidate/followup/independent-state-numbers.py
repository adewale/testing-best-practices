"""Submit exact JSON observations to the public checker and verify the input independently."""

import json
import os
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path


root = Path(sys.argv[1]).resolve()
checker = root / "testing-best-practices/scripts/check-state-map.py"
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
model = {
    "machine": "timestamp publication", "scope": "One nanosecond-resolution receipt and its published value",
    "initial": ["open"], "states": {"open": {"phase": "open"}, "published": {"phase": "final"}},
    "transitions": [{"from": "open", "action": "publish", "to": "published", "source": "submitted trace"}],
    "invariants": {"TimestampPreserved": {"when": {"phase": "final"}, "require": {"published": {"field": "captured"}}}},
}
trace_template = ('{"source":"audit recorder","steps":[{"state":"open","facts":{"phase":"open"}},'
                  '{"action":"publish","state":"published","facts":{"phase":"final","captured":CAPTURED,PUBLISHED}}]}')


with tempfile.TemporaryDirectory() as directory:
    scratch = Path(directory)
    # Add known, satisfying model facts. Replacements insert numeric JSON tokens before parsing.
    model["states"]["published"].update(captured="CAPTURED", published="CAPTURED")
    rows = []
    for fmt, captured, published in [
        ("decimal seconds control", "1795935123.000000001", "1795935123.000000001"),
        ("decimal seconds one-nanosecond difference", "1795935123.000000001", "1795935123.000000002"),
        ("integer nanoseconds control", "1795935123000000001", "1795935123000000001"),
        ("integer nanoseconds one-nanosecond difference", "1795935123000000001", "1795935123000000002"),
    ]:
        model_path, trace_path = scratch / "map.json", scratch / "trace.json"
        model_path.write_text(json.dumps(model).replace('"CAPTURED"', captured))
        wire = trace_template.replace("CAPTURED", captured).replace("PUBLISHED", '"published":' + published)
        trace_path.write_text(wire)
        inputs = json.loads(wire, parse_float=Decimal)["steps"][-1]["facts"]
        cmd = [sys.executable, str(checker), str(model_path), "--trace", str(trace_path)]
        proc = subprocess.run(cmd, env=env, cwd=scratch, text=True, capture_output=True)
        receipt = json.loads(proc.stdout)
        captured_trace = receipt.get("traces", [{}])[0]
        rows.append({"case": fmt, "wire_captured": captured, "wire_published": published,
                     "wire_numbers_equal": inputs["captured"] == inputs["published"],
                     "cli_exit": proc.returncode, "status": receipt["status"],
                     "checker_reported_facts": captured_trace["steps"][-1]["facts"] if "steps" in captured_trace else None,
                     "input_diagnostic": receipt.get("error"),
                     "findings": [f["kind"] for f in captured_trace.get("findings", [])]})
    assert [r["cli_exit"] for r in rows] == [2, 2, 0, 1]
    assert [r["wire_numbers_equal"] for r in rows] == [True, False, True, False]

print(json.dumps(rows, indent=2))
