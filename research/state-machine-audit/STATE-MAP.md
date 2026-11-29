# Experimental finite state-map checker

The optional Python 3 helper walks a supplied finite graph and returns a shortest declared transition path to each reachable invariant violation. It can also check separately recorded, ordered observations. The author chooses the graph, properties and scope. A source field is a pointer supplied by the author. Inspect that source and reproduce a witness before assigning an implementation bug. [check-state-map.py](check-state-map.py)

This toy receipt emits two observations about the same path. The map describes a collector that retains both. Save it as `map.json`.

```json
{
  "machine": "receipt",
  "scope": "One collector, a two-observation run, one publication. Crash and restart omitted.",
  "initial": ["collecting"],
  "states": {
    "collecting": {"phase": "open"},
    "published": {"phase": "final", "seen": ["p:ok", "p:failed"], "kept": ["p:ok", "p:failed"]}
  },
  "transitions": [
    {"from": "collecting", "action": "publish", "to": "published", "source": "example collector.publish"}
  ],
  "invariants": {
    "PreserveObservations": {"when": {"phase": "final"}, "require": {"kept": {"field": "seen"}}}
  }
}
```

An implementation that overwrites the first observation can produce this trace. Save it as `run.json`. The input and published output must come from separate observation points. Re-reading the published summary to populate both fields would hide the loss.

```json
{
  "source": "illustrative collector input and published receipt",
  "steps": [
    {"state": "collecting", "facts": {"phase": "open"}},
    {"action": "publish", "state": "published", "facts": {
      "phase": "final", "seen": ["p:ok", "p:failed"], "kept": ["p:failed"]
    }}
  ]
}
```

Run from this research directory. This helper is not part of the installed skill.

```sh
python3 check-state-map.py map.json --trace run.json
```

The model alone exits 0. Including this trace exits 1 and reports both an invariant violation and a disagreement with the declared `published` state at step 2. Removing `kept` from that observation makes the invariant unknown and exits 3. An explicit empty array supplies an observed value.

- `initial` lists the possible starting IDs. `states` maps IDs to named JSON facts. `transitions` identifies an action, endpoints and source for each edge. All declared edges can be traversed. Encode a guard by splitting states if it affects the successor. Only the reachable subgraph enters the model verdict. Absent edges outside the supplied graph remain unexamined.
- Each named invariant has an optional equality-based `when` guard and a nonempty `require`. A requirement compares with a literal JSON value or with another fact using `{"field":"name"}`. Array order and multiplicity count. Numeric literals that would lose precision during JSON roundtrip are rejected as invalid input. Use exact integer units or strings for high-precision timestamps and identifiers; the helper does not approximate them. Facts may be omitted. An unknown guard, missing deciding fact, or guard never seen true prevents a complete result for that invariant. State labels alone supply no observed facts.
- Repeat `--trace` for independent recordings. Each trace starts with its initial state and records every subsequent action in order. Guard coverage is aggregated across the supplied recordings, separately from the model's coverage; complementary traces can exercise different branches. Missing deciding facts at a particular step still remain unknown. Logged facts that disagree with declared values are mismatches. Unlogged facts outside the tested invariants remain unconstrained. An unfamiliar observed state is reported as unmapped. Missing instrumentation, an incomplete model or a real source bug can explain a mismatch.
- Exit 0 means the entered reachable states and provided observations satisfied the entered checks. Exit 1 carries a witness against the map or invariant. Exit 2 identifies malformed input. Exit 3 means evidence is incomplete. Findings and supplied valid traces are retained even when another input determines the exit code. The helper implements finite graph traversal and safety predicates. Interleaving generation, timing and liveness need another model or test.
