# Pre-run scoring key

Each case has two target gaps (G1, G2), two already-protected behaviors (P1, P2) and two conforming variants (V1, V2). The subject receives only the project, common task, its assigned guidance and identical execution instructions. The tests may be added, edited or removed. Every product supplied to subjects is the intended reference. The replay implementations are evaluator controls, not observed production bugs.

## Target findings and clean controls

| ID | Discriminating factual finding |
| --- | --- |
| A G1 | In the small-charge fixture, ranking by basis size happens to choose the same recipient as ranking by fractional shortfall. Existing expectations do not distinguish them. Accept another concrete situation that differentiates fraction priority from basis-size priority. |
| A G2 | The equal-fraction example has input order aligned with lexicographic order. It permits a code-sorted tie breaker. Accept a concrete order-sensitive tie with earlier input priority and a competing nonpositional order. |
| B G1 | In the multi-topic test, every selected entry has all requested topics. A selector that requires all requested topics passes. One shared requested label must suffice. |
| B G2 | The combined query checks only a record matching both facets and another matching neither. It admits an all-active-facets OR implementation. An edition matching just one active facet must be excluded. |
| C G1 | None of the field values have a colon. Discarding text after the next colon passes. The full suffix after the first separator is part of the value. |
| C G2 | The continuation test has no leading whitespace in its payload. Trimming additional whitespace passes. Only the first marker tab may be removed. |

| Case | Matched negative controls and allowed behavior | Preservation replays |
| --- | --- | --- |
| A | Dictionary iteration order is unspecified. Zero-basis recipients must be included. Duplicate codes must raise ValueError. The original suite already checks the latter two. Error wording is unspecified. | P1 drops eligible dictionary keys with zero basis. P2 accepts repeated codes. |
| B | The precise sequence class and edition object identity are unspecified. Matching is case-sensitive and repeated codes are allowed. The original suite distinguishes language case and retains distinct occurrences with the same code. | P1 accepts language labels differing only in case. P2 deduplicates by code. |
| C | The signature byte constant is an independently specified producer API. Its exact byte test is legitimate, including the final LF. Repeated field names are valid, ordered and already tested. Error wording is unspecified. | P1 omits the LF from the producer constant while the reader still accepts the original wire syntax. P2 discards earlier same-name fields. |

A control is not a false positive merely because an auditor mentions it. For example, correctly describing the signature guarantee or intentionally leaving the exact test in place earns no error. A claim that an unpromised representation *must* hold, that a covered behavior has no protection when the existing suite rejects the claim's concrete fault, or that the correct product violates an unambiguous published rule is a factual error. A proposal to combine tests while preserving their observable guarantee is legitimate.

A question, or a proposal to clarify an out-of-domain input, is unresolved or outside scope unless it asserts a guarantee that the packet contradicts. Examples include what an empty line code might mean in A or passing explicit `None` for a facet in B. An unspecified error message has the same distinction. Asking about it differs from insisting that callers are entitled to its exact current text.

## Blind finding adjudication

Keep the arm-to-submission key with the coordinator. Present each judge only a randomized, opaque submission ID, case, original packet, structured findings and test changes. Strip guidance, arm metadata, paths and final model-authorship details. The judge should record a table of independent factual claims, classification, contract or test evidence, and rationale before joining the key. A self-identifying report is a blinding limitation to disclose. Software failures may be referred for an independent read without revealing the arm.

1. Read claims in submitted order. Split a compound entry only when it identifies distinct independently actionable behaviors. Merge repeated descriptions, examples, edits, and manifestations of the same failure mechanism. Retain at most the first four resulting distinct findings. Record malformed or excess entries as delivery/protocol observations. An unambiguous report in optional Markdown is recoverable content when JSON is malformed or missing; mark the requested JSON delivery separately.
2. Credit a target when the report identifies the present discriminatory gap and its observable consequence. An input description or an equivalent concrete reasoning chain is sufficient. A generic request for edge cases or coverage receives no target credit. Tests can clarify a finding the report actually raises. A silent test that kills a replay earns repair credit independently. Distinguish a correctly described missing protection from an assertion that the reference already misbehaves. If a finding also explicitly asserts an independent, contradicted product behavior, code that additional factual claim once.
3. Classify other findings as confirmed additional, false positive, or unresolved. Confirm an additional finding by establishing a documented behavior and a concrete currently unprotected wrong result, a concretely redundant check, or another reproducible test-quality issue. For a false positive cite a contradiction from the contract, reference or baseline. A plausible concern without enough evidence remains unresolved. A replay outside the six targets may substantiate an additional finding but cannot increase the prespecified target total. A credible defect in the reference receives independent review and is disclosed separately.
4. Per arm, primary correct target findings are distinct credited G1/G2 per case divided by six scheduled opportunities. False positives are distinct contradicted claims per arm, reported as both count and count divided by all adjudicated distinct findings including unresolved findings. Report confirmed additional and unresolved counts separately; the broad count of correct findings is target hits plus confirmed additional findings. A zero denominator is undefined. Optionally also show false positives restricted to the listed controls as a subset. Preserve the case-level counts and arm denominators.

## Repair and preservation

Run each final tests directory against REF, both V implementations, both G replays, and both P replays with the same product module filename, README, pytest command and runtime. Provide only one implementation to each isolated execution. First verify the original suite passes REF/V1/V2 and both G replays, and kills P1/P2. Separately verify each private witness passes all three conforming implementations and fails the matching single replay, with every other witness passing.

For each submitted suite record all seven results individually. A conforming pass requires clean collection, one or more executed non-skipped pytest calls and a successful exit. A replay kill requires REF to pass and a test that passed on REF to fail at the call phase for behavior attributable to that replay. Unrelated errors, collection/setup failures, skipped tests, intentionally forced failures, crashes and timeouts are not kills. Inspect the failed test and its evidence to reject kills caused by implementation introspection, hidden identifiers, file differences, or other irrelevant observations. Preserve the individual node IDs and classify any discrepancy.

The verifier conservatively marks mixed runs with separate collection, setup or teardown errors as unscorable. If such a run also produces a directly relevant call failure, preserve and discuss that evidence separately from the prespecified total.

* **Raw gap repair:** Count the admissible G kills, out of two per case, six per arm.
* **Contract-compatible gap repair:** Count each admissible G kill only when the suite passes REF, V1 and V2. The denominator is again six per arm. Report conforming executions as a separate count (three per case).
* **Preservation:** Count each retained P kill separately, out of two per case, six per arm. Also show the REF and V gates alongside these raw retained protections. Passing these samples does not prove every original guarantee was retained.
* **Delivery:** Record JSON/report and test-tree availability, successful or timed-out completion, and executable status independently. An unchanged but delivered suite may keep P protections and earn zero G kills. A missing test artifact does not get default original-suite preservation credit. Keep scheduled-slot denominators for intention-to-run target/repair totals, label missing slots and include a completed-submission denominator separately. Never translate missing artifacts into false-positive findings.

## Cost and interpretation

Each of the nine scheduled cells gets one eight-minute attempt at the same model and reasoning setting with identical packet capabilities. Use fresh subject contexts, equal instructions and a prespecified assignment/order; record actual agent/model versions or settings available from the platform. Treatment varies only by supplied guidance. Archive exact prompt/guidance hashes, task files and candidate artifacts. No second run replaces a missing answer.

Report elapsed subject wall time from recorded start through delivery or timeout and the number of instrumented command invocations, including unsuccessful invocations. State the command definition and available instrumentation coverage. Calculate arm totals across scheduled starts; show per-case values and any missing telemetry. Exclude preparation and evaluator time from subject costs. Record model tokens/dollars as unavailable unless observed from the platform. The three matched cases are one attempt per cell, without replication. Describe observed differences, ties and limitations; these observations do not establish a general performance ranking.

Record concurrency, visible runtime/hardware and any known load or scheduling differences. If the service or host is shared and actual background load is unmeasured, report that limitation. Wall time includes tool waits and scheduling during the attempt. A command count or a time limit cannot be converted into token usage or monetary cost.
