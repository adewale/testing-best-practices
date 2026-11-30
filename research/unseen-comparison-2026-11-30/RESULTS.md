# Frozen comparison on fresh test gaps

This comparison found **no repair advantage for either supplied skill**. All
three arms repaired six target gaps, retained six sampled existing protections
and accepted all nine conforming executions. Our arm used more recorded commands.
The capped finding score was 5/6 for ours, 5–6/6 for OpenClaw and 6/6 without
guidance. Both reviewers credited all six target descriptions per arm when the
reporting cap was removed. This is a small, saturated experiment, not a general
ranking.

## Findings and repairs

| Measurement | Ours 0.3.5 | OpenClaw | No guidance |
|---|---:|---:|---:|
| Completed scheduled attempts | 3/3 | 3/3 | 3/3 |
| Correct target findings under frozen four-issue cap | 5/6 | 5–6/6 | 6/6 |
| Confirmed additional findings within cap | 7 | 6–7 | 6 |
| Broad correct findings within cap | 12 | 12 | 12 |
| False positives among scored claims | 0/12 | 0/12 | 0/12 |
| Unresolved scored claims | 0 | 0 | 0 |
| Explicit target descriptions, uncapped sensitivity analysis | 6/6 | 6/6 | 6/6 |
| Raw target fault detections, behaviorally attributed | 6/6 | 6/6 | 6/6 |
| Target detections with both permitted variants accepted | 6/6 | 6/6 | 6/6 |
| Retained sampled existing protections | 6/6 | 6/6 | 6/6 |
| Reference and permitted-variant executions passing | 9/9 | 9/9 | 9/9 |

Two reviewers independently classified the first four material claims in every
opaque report, then inspected all 61 failed test calls across the 36 fault
executions. All failures were attributable to the specified behavior, with no
collection/setup errors or implementation-introspection credit. Both reviews
were hashed before the arm key was joined. Each arm has 12 scored claims, rather
than an unrestricted claim that every sentence in its reports is correct.

The primary finding range is a real adjudication limit. Our case C report placed
the continuation-marker target after four other independently actionable claims.
Both judges count that target outside the cap. For OpenClaw's case C, a
space-only-line distinction appears in an edit description. One reviewer counts
it as an additional finding before the target; the other treats it as a test edit
that does not independently assert a baseline gap. Preserve both reviews and the
5–6 range. The uncapped result is labelled separately, not substituted for the
frozen primary rule. [Blinded reconciliation](BLIND-RECONCILIATION.md)

The legitimate exact-byte producer-signature assertion was retained in all three
case C repairs. Its final LF protects an independently specified export; the
reader's behavior is a distinct contract. Permitted dictionary order, sequence
class, object identity, exception wording and serialization implementation
changes were accepted by the applicable controls.

## Observed cost

| Measurement, summed over three attempts | Ours | OpenClaw | No guidance |
|---|---:|---:|---:|
| Instrumented command invocations | 238 | 179 | 114 |
| Command wall seconds | 73.1 | 69.7 | 41.2 |
| Child CPU seconds | 36.5 | 30.4 | 22.1 |
| Coordinator-observed delivery minutes | 22.0 | 22.5 | 18.3 |
| Last artifact activity to observed delivery, summed minutes | 20.3–22.0 | 18.6–22.5 | 13.9–18.3 |

Command counts include failed invocations, including deliberately failing fault
probes. One invocation can launch multiple subprocesses. The recorder captures
child command CPU, not model inference. Delivery was timestamped when the
coordinator observed the final answer; its delay is included. The last artifact
write gives a lower activity bound, not an exact inference-completion time.
These windows expose the observation lag instead of reporting spurious timing
precision. Preparation, evaluator and judge work are excluded from subject cost.
Token usage, monetary cost, internal model build and background host load were
unavailable. Do not convert these counts into dollars or tokens. [Cost records](costs.json)

Our frozen installed package has 26 files and 237,522 bytes, with a 27,091-byte
entry. The selected OpenClaw guidance and license have eight files and 40,013
bytes. These are input-size observations; the actual guidance read and the work
chosen by a subject also affect cost. The command totals do not establish that
every extra command was caused by package size.

## Frozen design and scope

The first three qualifying newly authored cases were committed before any subject
ran. Their products are correct; the target defects are missing discrimination
in their existing tests. Withheld faulty implementations test repair quality.
This is not a claim to have discovered six production bugs.

| Case | Original tests | Withheld target gaps | Independent protections retained |
|---|---:|---|---|
| A, integer charge allocation | 9 | Fraction priority; input-position ties | Zero-basis output entries; duplicate-code rejection |
| B, edition selection | 4 | Any requested topic; all active facets | Case-sensitive labels; repeated-code occurrences |
| C, production-note reader | 8 | Value after first colon; exactly one marker tab | Producer bytes including LF; repeated fields |

An independent pre-run reviewer wrote public-contract probes before seeing the
curator's source projections. Broader grids covered 756 allocations, 25 facet
combinations and 64 wire encodings. Native and container qualification matched
on 42 baseline/witness executions each; independent replacement-suite controls
also checked that the public scorer distinguishes repair, conformance and lost
preservation. [Qualification review](core/validation-independent/REVIEW.md)

Each of nine fresh subjects used Astra 6.2 at maximum reasoning, one eight-minute
attempt and the same task, runtime and permitted edits. Balanced order varied
which guidance arm saw each case first, second or third. At most two subjects
ran simultaneously while repository audits continued. Product and README edits,
network, outside sources and subagents were forbidden. Subject isolation was
instructional, not an operating-system file boundary. Every protected input
hash remained unchanged. Candidate execution used bounded offline Docker runs.
The subject runtime was Python 3.12.14/pytest 9.1.1; the qualified evaluator used
Python 3.13.9/pytest 9.1.1 in an immutable image.

The core was sealed at SHA-256
`3dd996fba3ddae2bdbf29089b0d6648e6430b5e788c3c1f3805a850240c4f914`;
the combined packet/treatment freeze is
`484ad262a405002448d72d73340b29ebaf0fd8dcf8d3b7c231a3c3862dd12281`.
The frozen arm revisions were our 0.3.5 at `683cc411c3d1cb26b45f1b02fa6e8a30f84a2ff6`
and OpenClaw at `aa6e95be026a802f169cbd8167b922d1df8ba43f`.
[Treatment manifest](guidance-manifest.json) · [Execution](execution.json) ·
[Both reviews](judges/) · [Machine results](RESULTS.json)

Freshness means newly authored and withheld from these subjects. Training
exposure is unknown. Three tiny Python cases, one attempt per cell, same-family
model reviewers and shared scheduling cannot establish comparative reliability
on large suites or rare failures. No attempt or case was replaced after output.
OpenClaw's whole-subsystem campaign and production-seam removal were not tested;
the task allowed only test edits. Now-public cases are calibration material,
not future unseen evaluation cases.

## What this changes

The result favors a cheap, bounded audit before more machinery. Native fault and
permitted-change controls established repair quality more clearly than report
verbosity or self-reported mutation totals. The cap also shows that bundled
issue descriptions can confound prioritization with detection. A future study
should state issue-unit rules in the task, retain this historical scoring, use
new harder contract/owner cases and repeated trials, and stop expanding a screen
that remains at a repair ceiling.

The post-study 0.3.6 changes repair E47's keyword-only persistence grader and
E24's JSON-only interpretation of advertised YAML recordings. They reuse the
behavioral runner and semantic decoder, accept valid alternatives and narrow
unproven claims. Guidance no longer demands a new permanent check for every
lesson. Exact integer evidence must also survive tool transport: a reviewer
clarification preserves decimal strings after a JavaScript number round-trip
rounded intermediate values. These are concrete instrument and guidance fixes;
this study evaluated 0.3.5 and supplies no measured model uplift for 0.3.6.
