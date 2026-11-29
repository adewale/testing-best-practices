#!/usr/bin/env python3
"""Exercise the research state-map CLI and the reference's real Python constructor."""
import copy
import json
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "testing-best-practices"
EXPERIMENT = ROOT / "research" / "state-machine-audit"
TOOL = EXPERIMENT / "check-state-map.py"
REFERENCE = EXPERIMENT / "STATE-MAP.md"


def edge(before, action, after):
    return {"from": before, "action": action, "to": after, "source": f"test fixture {action}"}


class StateAuditTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        examples = re.findall(r"```json\n(.*?)\n```", REFERENCE.read_text(), re.DOTALL)
        self.model, self.trace = map(json.loads, examples)

    def run_tool(self, model, *traces):
        def write(name, data):
            path = self.directory / name
            path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
            return str(path)

        cmd = [sys.executable, str(TOOL), write("map.json", model)]
        for n, trace in enumerate(traces):
            cmd.extend(["--trace", write(f"trace-{n}.json", trace)])
        process = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(process.stderr, "")
        return process.returncode, json.loads(process.stdout)

    def test_published_example_preserves_independent_input_and_output(self):
        code, model_only = self.run_tool(self.model)
        self.assertEqual((code, model_only["status"], model_only["traces"]), (0, "checked", []))
        code, report = self.run_tool(self.model, self.trace)
        self.assertEqual(code, 1)
        observed = report["traces"][0]
        self.assertEqual(observed["steps"], self.trace["steps"])
        violations = [f for f in observed["findings"] if f["kind"] == "invariant-violation"]
        self.assertEqual([(f["invariant"], f["step"], f["differences"]) for f in violations],
                         [("PreserveObservations", 2, {"kept": {"observed": ["p:failed"],
                                                               "expected": ["p:ok", "p:failed"]}})])
        self.assertIn("observation-mismatch", {f["kind"] for f in observed["findings"]})
        good = copy.deepcopy(self.trace)
        good["steps"][1]["facts"]["kept"] = ["p:ok", "p:failed"]
        self.assertEqual(self.run_tool(self.model, good)[0], 0)
        del good["steps"][1]["facts"]["kept"]
        code, report = self.run_tool(self.model, good)
        self.assertEqual(code, 3)
        self.assertEqual(report["traces"][0]["findings"][0]["missing"], ["kept"])

    def test_complementary_traces_share_observed_coverage(self):
        model = {
            "machine": "two branches", "scope": "Two legal starting branches; no transitions.",
            "initial": ["left", "right"],
            "states": {"left": {"side": "L", "ok": True}, "right": {"side": "R", "ok": True}},
            "transitions": [],
            "invariants": {
                "Left": {"when": {"side": "L"}, "require": {"ok": True}},
                "Right": {"when": {"side": "R"}, "require": {"ok": True}},
            },
        }
        left = {"source": "left recording", "steps": [{"state": "left", "facts": model["states"]["left"]}]}
        right = {"source": "right recording", "steps": [{"state": "right", "facts": model["states"]["right"]}]}
        code, report = self.run_tool(model, left)
        self.assertEqual(code, 3)
        self.assertEqual(report["trace_coverage"], [{"kind": "guard-never-observed-true", "invariant": "Right"}])
        self.assertEqual(self.run_tool(model, left, right)[0], 0)
        self.assertEqual(self.run_tool(model, left, left)[0], 3)
        broken = copy.deepcopy(right)
        broken["steps"][0]["facts"]["ok"] = False
        self.assertEqual(self.run_tool(model, left, broken)[0], 1)

    def test_lost_update_has_a_reachable_interleaving(self):
        states = {s: {"phase": "writing"} for s in ["start", "A read", "both read", "A wrote"]}
        states["B wrote"] = {"phase": "finished", "accepted": 2, "stored": 1}
        states["unreachable"] = {"phase": "finished", "accepted": 9, "stored": 0}
        model = {"machine": "counter", "scope": "Two accepted writes, the same revision can be read twice",
                 "initial": ["start"], "states": states, "transitions": [
                     edge("start", "read A", "A read"), edge("A read", "read B", "both read"),
                     edge("both read", "write A", "A wrote"), edge("A wrote", "write B", "B wrote"),
                     edge("A read", "retry read A", "A read")],
                 "invariants": {"NoLostUpdate": {"when": {"phase": "finished"},
                                                "require": {"stored": {"field": "accepted"}}}}}
        code, report = self.run_tool(model)
        self.assertEqual(code, 1)
        self.assertEqual(report["model"]["unreachable_states"], ["unreachable"])
        issue, = report["model"]["findings"]
        self.assertEqual(issue["differences"], {"stored": {"expected": 2, "observed": 1}})
        self.assertEqual(issue["witness"], {"initial": "start", "steps": model["transitions"][:4]})
        # The first listed route now takes a detour. The witness still uses the shorter interleaving.
        states["paused"] = {"phase": "writing"}
        model["transitions"][:0] = [edge("start", "pause A", "paused"), edge("paused", "resume A", "A read")]
        _, longer = self.run_tool(model)
        self.assertEqual(longer["model"]["findings"][0]["witness"], issue["witness"])
        states["B wrote"]["stored"] = 2
        self.assertEqual(self.run_tool(model)[0], 0)
        del states["B wrote"]["accepted"]
        self.assertEqual(self.run_tool(model)[0], 3)

    def test_unavailable_and_completed_failure_have_distinct_payloads(self):
        states = {"awaiting": {"phase": "open"},
                  "failed": {"phase": "final", "decision": "failed", "execution": "completed", "attempts": 1},
                  "unavailable": {"phase": "provisional", "decision": None, "execution": "unavailable"}}
        model = {"machine": "result", "scope": "One evaluation with two possible process outcomes",
                 "initial": ["awaiting"], "states": states, "transitions": [
                     edge("awaiting", "process exits", "failed"), edge("awaiting", "process exits", "unavailable")],
                 "invariants": {"FinalNeedsExecution": {"when": {"phase": "final"},
                                                        "require": {"execution": "completed", "attempts": 1}},
                                "ProvisionalHasNoDecision": {"when": {"phase": "provisional"},
                                                             "require": {"decision": None}}}}
        self.assertEqual(self.run_tool(model)[0], 0)
        states["unavailable"].update(phase="final", decision="passed")
        code, report = self.run_tool(model)
        self.assertEqual(code, 1)
        violation = next(f for f in report["model"]["findings"] if f["kind"] == "invariant-violation")
        self.assertEqual(violation["differences"], {"execution": {"expected": "completed", "observed": "unavailable"}})
        self.assertEqual(violation["missing"], ["attempts"])
        states["failed"]["attempts"] = True
        _, report = self.run_tool(model)
        self.assertIn("failed", [f.get("state") for f in report["model"]["findings"] if f["kind"] == "invariant-violation"])

    def test_unknown_state_vacuous_guard_and_missing_observations(self):
        self.trace["steps"][1] = {"action": "recover", "state": "new protocol", "facts": {}}
        code, report = self.run_tool(self.model, self.trace)
        self.assertEqual(code, 3)
        kinds = {f["kind"] for f in report["traces"][0]["findings"]}
        self.assertEqual(kinds, {"unmapped-state", "unknown-guard"})
        self.assertEqual(report["trace_coverage"],
                         [{"kind": "guard-never-observed-true", "invariant": "PreserveObservations"}])
        self.model["states"]["published"]["phase"] = "in progress"
        code, report = self.run_tool(self.model)
        self.assertEqual((code, report["model"]["findings"]),
                         (3, [{"kind": "guard-never-observed-true", "invariant": "PreserveObservations"}]))

    def test_ordered_observation_must_follow_an_edge(self):
        good = copy.deepcopy(self.trace)
        good["steps"][1]["facts"] = self.model["states"]["published"]
        repeated = copy.deepcopy(good)
        repeated["steps"].append(copy.deepcopy(good["steps"][1]))
        code, report = self.run_tool(self.model, repeated, good)
        self.assertEqual(code, 1)
        first, second = report["traces"]
        issue, = first["findings"]
        self.assertEqual((issue["kind"], issue["step"]), ("transition-mismatch", 3))
        self.assertEqual(len(first["steps"]), 3)
        self.assertEqual(second["findings"], [])
        self.model["transitions"].append(edge("published", "publish", "published"))
        self.assertEqual(self.run_tool(self.model, repeated)[0], 0)

    def test_malformed_inputs_are_distinct_and_do_not_hide_other_trace_findings(self):
        code, report = self.run_tool(self.model, self.trace, '{"source":"one","source":"two","steps":[]}')
        self.assertEqual((code, report["status"]), (2, "invalid-input"))
        self.assertIn("invariant-violation", [f["kind"] for f in report["traces"][0]["findings"]])
        self.assertIn("duplicate JSON key", report["traces"][1]["findings"][0]["error"])
        broken_step = copy.deepcopy(self.trace)
        broken_step["steps"].extend([{"action": "malformed"}, copy.deepcopy(self.trace["steps"][1])])
        code, report = self.run_tool(self.model, broken_step)
        self.assertEqual(code, 2)
        captured = report["traces"][0]
        self.assertEqual(captured["steps"], broken_step["steps"])
        self.assertEqual([f["step"] for f in captured["findings"] if f["kind"] == "invariant-violation"], [2, 4])
        self.assertEqual([f["kind"] for f in captured["findings"] if f["step"] == 3], ["invalid-input"])
        self.assertNotIn("transition-mismatch", [f["kind"] for f in captured["findings"]])
        for body in ["{}", "[]"]:
            with self.subTest(body=body):
                self.assertEqual(self.run_tool(body)[0], 2)
        self.model["transitions"][0]["to"] = "misspelled"
        self.assertEqual(self.run_tool(self.model)[0], 2)

    def test_json_facts_preserve_numeric_evidence(self):
        final = self.model["states"]["published"]
        final.update(quoted_number="replace numeric token here", total=10**23)
        self.model["invariants"]["SameTotal"] = {
            "when": {"phase": "final"}, "require": {"quoted_number": {"field": "total"}}}
        template = json.dumps(self.model)
        for token, expected in [
            ("1e23", 0), ("100000000000000000000000", 0),
            ("99999999999999991611392", 1), ("1e22", 1),
            ("1795935123.000000001", 2), ("1795935123.000000002", 2),
            ("1e999", 2), ("1e-999", 2), ("NaN", 2),
        ]:
            with self.subTest(token=token):
                code, report = self.run_tool(template.replace('"replace numeric token here"', token))
                self.assertEqual(code, expected)
                if code == 2:
                    self.assertIn("number", report["error"])

    def test_published_nonempty_constructor_owns_its_membership(self):
        helpers = runpy.run_path(str(EXPERIMENT / "observe_alias.py"))
        reference = SKILL / "references" / "correctness-by-construction.md"
        constructor = helpers["load_example"](reference.read_text())
        source = ["one", "two"]
        value = constructor(source)
        source.clear()
        self.assertEqual((value.first, value.items), ("one", ("one", "two")))
        self.assertEqual(constructor(iter(["one"])).first, "one")
        for empty in [[], (), iter(())]:
            with self.assertRaises(ValueError):
                constructor(empty)
        self.assertEqual(list(helpers["observations"](constructor)),
                         [json.loads(line) for line in (EXPERIMENT / "owned.jsonl").read_text().splitlines()])


if __name__ == "__main__":
    unittest.main()
