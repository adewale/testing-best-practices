#!/usr/bin/env python3
"""Check a supplied finite state graph and optional ordered observations."""
import argparse
import json
import math
from collections import deque
from decimal import Decimal, InvalidOperation
from pathlib import Path


def object_from_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def read_json(path):
    def nonfinite(value):
        raise ValueError(f"invalid JSON number {value}")

    def finite_float(raw):
        value = float(raw)
        if not math.isfinite(value):
            nonfinite(raw)
        try:
            original = Decimal(raw)
        except InvalidOperation as exc:
            raise ValueError(f"invalid decimal exponent: {raw}") from exc
        if original != Decimal(str(value)):
            raise ValueError(f"number exceeds round-trip precision: {raw}")
        return value

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=object_from_pairs,
                      parse_constant=nonfinite, parse_float=finite_float)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, required, optional=()):
    check(isinstance(value, dict), "expected an object")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    check(not missing and not extra, f"missing fields {sorted(missing)}, unexpected fields {sorted(extra)}")


def name(value):
    return isinstance(value, str) and bool(value.strip())


def validate_map(model):
    fields(model, ["machine", "scope", "initial", "states", "transitions", "invariants"])
    check(name(model["machine"]) and name(model["scope"]), "supply a machine name and audit scope")
    states = model["states"]
    check(isinstance(states, dict) and states, "states must be a nonempty object")
    for state, facts in states.items():
        check(name(state) and isinstance(facts, dict), f"expected a named state with facts at {state!r}")
    initial = model["initial"]
    check(isinstance(initial, list) and initial and all(name(s) and s in states for s in initial),
          "initial must name at least one declared starting state")
    check(len(initial) == len(set(initial)), "duplicate initial state")
    check(isinstance(model["transitions"], list), "transitions must be an array")
    for edge in model["transitions"]:
        fields(edge, ["from", "action", "to", "source"])
        check(all(name(v) for v in edge.values()), f"transition fields must be nonempty strings: {edge}")
        check(edge["from"] in states and edge["to"] in states, f"undeclared transition endpoint: {edge}")
    rules = model["invariants"]
    check(isinstance(rules, dict) and rules, "supply at least one invariant")
    for identifier, rule in rules.items():
        fields(rule, ["require"], ["when"])
        check(name(identifier) and isinstance(rule.get("when", {}), dict), f"invalid guard for {identifier!r}")
        check(isinstance(rule["require"], dict) and rule["require"], f"empty requirement for {identifier!r}")
        for value in rule["require"].values():
            if isinstance(value, dict) and value.keys() == {"field"}:
                check(name(value["field"]), f"invalid field reference in {identifier!r}")


def equal(a, b):
    # JSON booleans are distinct from numbers, even inside arrays and objects.
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return Decimal(str(a)) == Decimal(str(b))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    return a == b


def assess(facts, rules, active):
    findings = []
    for identifier, rule in rules.items():
        guard = rule.get("when", {})
        if any(key in facts and not equal(facts[key], value) for key, value in guard.items()):
            continue
        missing = guard.keys() - facts.keys()
        if missing:
            findings.append({"kind": "unknown-guard", "invariant": identifier, "missing": sorted(missing)})
            continue
        active.add(identifier)
        differences = {}
        for key, expected in rule["require"].items():
            if key not in facts:
                missing.add(key)
            if isinstance(expected, dict) and expected.keys() == {"field"}:
                other = expected["field"]
                if other not in facts:
                    missing.add(other)
                    continue
                expected = facts[other]
            if key in facts and not equal(facts[key], expected):
                differences[key] = {"observed": facts[key], "expected": expected}
        if differences or missing:
            findings.append({"kind": "invariant-violation" if differences else "unknown-facts",
                             "invariant": identifier, "differences": differences, "missing": sorted(missing)})
    return findings


def unexercised(rules, active):
    return [{"kind": "guard-never-observed-true", "invariant": rule} for rule in rules if rule not in active]


def route(state, parents):
    steps = []
    while parents[state] is not None:
        edge = parents[state]
        steps.append(edge)
        state = edge["from"]
    return {"initial": state, "steps": list(reversed(steps))}


def explore(model, outgoing):
    parents = dict.fromkeys(model["initial"])
    queue = deque(parents)
    findings = []
    active = set()
    while queue:
        state = queue.popleft()
        facts = model["states"][state]
        for issue in assess(facts, model["invariants"], active):
            findings.append(dict(issue, state=state, facts=facts, witness=route(state, parents)))
        for edge in outgoing[state]:
            target = edge["to"]
            if target not in parents:
                parents[target] = edge
                queue.append(target)
    findings.extend(unexercised(model["invariants"], active))
    return {"reachable_states": list(parents), "unreachable_states": sorted(model["states"].keys() - parents.keys()),
            "findings": findings}


def check_trace(model, outgoing, trace, active):
    fields(trace, ["source", "steps"])
    steps = trace["steps"]
    check(name(trace["source"]) and isinstance(steps, list) and steps, "supply a trace source and ordered steps")
    findings = []
    previous = None
    for index, step in enumerate(steps):
        try:
            fields(step, ["state", "facts"] if index == 0 else ["action", "state", "facts"])
            state, facts = step["state"], step["facts"]
            check(name(state) and isinstance(facts, dict), "invalid state or facts")
            check(index == 0 or name(step["action"]), "invalid action")
        except ValueError as exc:
            findings.append({"kind": "invalid-input", "step": index + 1, "error": str(exc)})
            previous = None
            continue
        issues = assess(facts, model["invariants"], active)
        if state not in model["states"]:
            issues.append({"kind": "unmapped-state", "state": state})
        else:
            if index == 0 and state not in model["initial"]:
                issues.append({"kind": "initial-mismatch", "state": state})
            if previous in outgoing and not any(
                    e["action"] == step["action"] and e["to"] == state for e in outgoing[previous]):
                issues.append({"kind": "transition-mismatch", "from": previous, "action": step["action"], "to": state})
            for key, expected in model["states"][state].items():
                if key in facts and not equal(facts[key], expected):
                    issues.append({"kind": "observation-mismatch", "field": key, "expected": expected, "observed": facts[key]})
        findings.extend(dict(issue, step=index + 1) for issue in issues)
        previous = state
    return {"source": trace["source"], "steps": steps, "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", type=Path)
    parser.add_argument("--trace", type=Path, action="append", default=[])
    args = parser.parse_args()
    try:
        model = read_json(args.map)
        validate_map(model)
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "invalid-input", "file": str(args.map), "error": str(exc)}))
        return 2
    outgoing = {state: [] for state in model["states"]}
    for edge in model["transitions"]:
        outgoing[edge["from"]].append(edge)
    graph = explore(model, outgoing)
    traces = []
    trace_active = set()
    kinds = {issue["kind"] for issue in graph["findings"]}
    for path in args.trace:
        try:
            result = check_trace(model, outgoing, read_json(path), trace_active)
        except (OSError, ValueError) as exc:
            result = {"findings": [{"kind": "invalid-input", "error": str(exc)}]}
        traces.append(dict(result, file=str(path)))
        kinds.update(issue["kind"] for issue in result["findings"])
    trace_coverage = unexercised(model["invariants"], trace_active) if args.trace else []
    kinds.update(issue["kind"] for issue in trace_coverage)
    if "invalid-input" in kinds:
        status, code = "invalid-input", 2
    elif kinds & {"invariant-violation", "initial-mismatch", "transition-mismatch", "observation-mismatch"}:
        status, code = "counterexample", 1
    elif kinds:
        status, code = "incomplete", 3
    else:
        status, code = "checked", 0
    print(json.dumps({"status": status, "machine": model["machine"], "scope": model["scope"],
                      "model": graph, "traces": traces, "trace_coverage": trace_coverage}, indent=2, allow_nan=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
