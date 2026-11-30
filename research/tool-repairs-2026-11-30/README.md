# Post-study grader and routing repairs, 0.3.6

These repairs follow the portfolio audit and the separately frozen comparison of
**0.3.5**. They establish concrete instrument behavior, not a model-quality gain.
No new model attempts were run with 0.3.6.

| Submitted test/artifact | Previous grader | Repaired grader | Evidence |
|---|---|---|---|
| E47 compares the original store instead of the loaded store | Accepted | Rejected | Both lost-TTL faults survive the submitted assertion |
| E47 compact deterministic whole-state tests | Rejected for syntax/breadth vocabulary | Accepted | Detect five faults and pass the alternate codec |
| E47 correct equality with operands reversed | Accepted by syntax screen | Accepted after execution | Each TTL fault fails its corresponding format |
| E24 ordinary block YAML, semantically equal to JSON | Rejected | Accepted | The same provider-shape criterion runs after decoding |
| E24 valid JSON and JSON-compatible YAML | Accepted | Accepted | No extension-specific rejection |
| E24 malformed/wrong-shape YAML and original bad mock | Rejected | Rejected | Existing and new negative controls remain meaningful |

[Before/after process records](before-after.json) run both graders against the
same retained staged submissions. The before scripts are exact historical
sources under `before-static-oracles/`. [Public-route input and source
manifest](post-study-inputs.json) identifies what was executed. Hashes are
informational identifiers of these historical inputs; future live tools need
not retain identical implementation bytes.

E47 reuses the existing `behavioral_oracle.grade` runner, including bounded
offline Docker for submitted tests. Its two correct codecs differ in record
order and storage encoding. Five independent faults lose JSON TTLs, binary
TTLs, empty-valued records, set types or list contents. This finite set does
not establish complete persistence coverage. [Trusted controls](E47-trusted-calibrations.json)
and [isolated execution](E47-isolated-grading.json) preserve the initial results.
The subsequent compact example copies its mutable inputs so they do not alias
its expected values; its accepted reruns are separate evidence.
[Independent expectations](E47-independent-expectations.json)

[Exact assertion-neighbor controls](E47-assertion-neighbors.json) show that the
original-object assertion misses both TTL faults and the correct reversed
assertion detects them. The [public caller](E47-public-route.json) accepted all
three positive suites and rejected all five negative suites. Its structured
result files retain the oracle outcome and process status. No qualitative
judge ran, so rubric scores remain null/provisional.

E24 now uses JSON or safe YAML decoding for the advertised recording format,
with a directly declared PyYAML dependency. A missing decoder returns the
declared unavailable exit code rather than a completed rejection.
[Six public-caller controls and missing dependency](E24-validation.json)

**E24 remains a partial static screen.** It does not execute the client test,
prove recording provenance, establish all schema/cassette forms, or prove
provider-drift detection. Those claims require native project evidence or
calibrated qualitative assessment. Its manifest and eval metadata now state
that limit instead of presenting shape inspection as runtime proof.
If only a recording/contract reference is present, the diagnostic also marks
provider shape unverified. [Reference-only branch and unchanged six calibration
decisions](E24-reference-only-scope.json)

The installable entry is now 8,435 bytes versus the compared version's 27,091,
a 68.86% reduction in entry text. Detailed principles and mode workflows were
moved intact into `references/working-principles.md`; the routing edit does not
establish a corresponding reduction in total reading, latency, tokens or cost.
[Move preservation](routing-refactor.json) · [Final entry measurement](routing-final.json)

The skill also withdraws its demand for a permanent check for every lesson.
Repair the existing enforcing owner and native test; retain independent ingress,
security, engine, storage and external-failure checks. Production outputs may
share a canonical calculation, while test expectations remain independently
derived. Exact large integers must survive tool transport; the frozen study
retains the original rounded reviewer intermediates and a separately hashed,
lossless clarification.

The initial [full local gate](full-gate.log) completed with exit 0, including 59 fixture
oracles, runner/behavioral controls, registry checks, receipt verification,
package boundaries and mini-repositories. [Command receipt](full-gate-receipt.json)
It ran before the routing move. The documentation/static/package checks were
rerun afterwards, but did not cover the ablation preparation affected by that
move. Hosted CI at `71b6b89` correctly rejected nine stale ablation targets.
The failed hosted run is retained separately; its failure is not a grader pass.
The static 100-point rubric in that log is a presence/consistency screen, not
evidence of model uplift or superiority over OpenClaw.

## Correcting experiment ownership after the move

Released harness 0.6.0 can remove a whole reference, but its section/list-item
content edits apply only to the entry file. The nine old conditions cannot be
materialized against subsections of the moved reference. Their historical
[definitions and source revisions](retired-section-ablations.json) remain intact;
they are retired from current enrollment rather than relabelled as completed
or replaced by instruction-only removal.
All 48 shared benchmark cases and 59 fixture oracles remain enrolled; these
retired entries are optional experimental treatment definitions, not deleted
product-regression cases.

The live manifest now declares two actual conditions: remove the routing matrix,
or remove the detailed-principles reference while retaining the identical router
and every other file. The existing preparation test exercises three case pairs
and checks that exact scope. The reference ablation estimates a resource's
contribution, not a particular rule's causal effect. No model attempts have run
on it; these new conditions are not directly comparable with the historical nine.
Fine-grained content targets inside references remain an upstream capability
follow-up. The finite E58 calibration link also follows its actual new owner.

The corrected [full local gate](final-full-gate.log) completed with exit 0 after
these changes, including all 59 fixture oracles and native task preparation.
[Final command and source receipt](final-full-gate-receipt.json) ·
[Prepared case pairs](routing-prepare/tasks.jsonl)

All four hosted check types passed on exact revision
`5e04320f5a371eea8412be541f7dfb559057dbf1`, including the complete deterministic
gate, rebuilt container and isolated candidate smoke checks.
[Five successful check records](ci-5e04320-completed.json)
