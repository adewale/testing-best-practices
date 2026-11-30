# What the revised skill and tools actually establish

This record describes the 0.3.4 checkpoints. The [subsequent PR41 design-review changes](../pr41-design-review/README.md) introduce explicit submission and grade channels, seeded state fixtures and a research-only graph checker. They leave the historical receipts below intact.

The implementation starts from `a14d3531f5a501a22ba0999594056dad78249179` (skill 0.3.3). The revised skill is 0.3.4. These are targeted known-case controls and a fresh source review, not a comparative model-effect benchmark.

## Structural repairs

- Validated process, judge and oracle outcomes own the grade and exit decision. A completed rejection remains a valid assessment with a failing overall exit. An unavailable required execution cannot acquire a final grade.
- The evaluation registry explicitly enrolls 56 required fixtures and 23 judge-only cases. Required artifacts cannot disappear into directory discovery. Calibration needs both nonempty positive and negative groups; a zero-case self-test cannot publish a successful calibration.
- Judge intake captures a complete bounded UTF-8 submission before evaluation, including hidden workflows, YAML and extensionless files. Unsupported, unreadable or incomplete intake remains provisional. Its byte budget is an explicit runtime option. No subject code is executed by text intake.
- The published nonempty container owns a tuple snapshot. The state-map helper distinguishes counterexamples, incomplete evidence and malformed input. It refuses numeric observations that cannot round-trip, preserving exact integer units and distinct logical numeric values.

## Replays and independent follow-up

[Thirteen paired CLI controls](outcome-controls/README.md) use actual processes with deterministic judge responses, unchanged task inputs and the two runner implementations. They retain completed acceptance and rejection while eliminating demonstrated false final grades and missing workflow input. A live model judge was not used.

The numeric-admission follow-up has a separate `f89e42e7` baseline. Four pairs confirm that decoding cannot round a below-threshold score into a pass or an out-of-range score into the accepted domain. Legitimate fractional passing and failing grades remain available. Unsupported precision remains unavailable evidence. The [receipts](outcome-controls/numeric-admission.json) and ordinary runner regression checks retain that distinction.

[The alias experiment](README.md) executes the actual baseline and repaired Markdown examples. The independently observed Python recordings agree with the bounded TLA+ model results. The model covers one caller, collection lengths zero and one, construction, clearing and reading; it is not a proof about arbitrary Python.

A fresh separate reviewer froze an intermediate candidate before reading its source. It found three additional mechanisms: required YAML absent from judge intake; distinct high-precision decimal observations folded into one value; and empty positive/negative calibration groups accepted. Those findings are retained in the portfolio's candidate report, together with their source revisions and controlled witnesses. The final implementation was independently checked on a second scoped source snapshot:

| Boundary | Before | After |
|---|---|---|
| E70 YAML-only submission | Oracle accepted; requested judge never received the artifact | Judge receives `ci.yml`, returns a final grade; exit 0 |
| E76 hidden workflow present/absent | Different oracle verdicts but identical judge input | Judge input includes the supplied workflow and changes when it is omitted |
| Nanosecond decimal facts | Distinct values reported equal, exit 0 | Unsupported precision explicitly refused, exit 2; exact integer-nanosecond control passes and its one-unit difference fails |
| Empty calibration groups | Zero negative cases, or zero cases in both groups, exit 0 | Invalid enrollment, exit 1 |
| Failed judge and same-second runs | Known default-main controls accepted a nonzero judge or overwrote evidence | Failed judge remains provisional with its exit; same-second runs retain distinct receipts |

The intermediate candidate and final scoped source have separate manifests. Worked examples in the guide can lead a reviewer toward known patterns; these are guided verification when applicable, not blind novel discovery. No skill ranking or portfolio discovery rate follows from this table.

## Local gates

The full `skill-development/scripts/check-all.py` non-model gate passed with Python 3.12.14, Go 1.27.4 and Node 24.22.3. This includes all fixture oracles, runner/receipt regressions and the new state-map checks. Ruff 0.16.0 and the install-boundary check also passed. The installed skill has no Everystate dependency; model exploration used the separately pinned upstream WASM artifact described in the alias experiment.

The first hosted checkpoint, `aef4f87`, then failed its development audit: an independent Git-only installation policy still allowed only Markdown. The earlier local run had not seen the then-untracked script. The canonical installation checker had accepted it. The repair removes that copied policy and delegates to the canonical checker, including working-tree files. During this review, actual schema validation also found that all 79 new registry entries were rejected by the old published schema, while the handwritten validator passed them. Registry shape now has one declarative owner; the validator consumes that schema and retains separate fixture/coverage checks. Its development dependency is explicit.

[Package and schema controls](check-package-boundary.py) admit the real installed tool through both entry points, reject untracked generated run data through both, accept the current registry, and reject missing enrollment, unknown fields and a malformed collection. The eight controls run in the non-model gate. This checkpoint failure and the following repairs are separate from the intermediate candidate review above.

All local non-model gates then passed on committed `f89e42e7`. All four hosted workflows passed on that exact checkpoint, including [eval integrity and isolated candidate checks](https://github.com/adewale/testing-best-practices/actions/runs/46240241356). [Checkpoint statuses](ci-checkpoints.json) retain the preceding failed run separately.

After the decoder follow-up, the Python 3.12 local gate passed again. Hosted checkpoint `2b7844a3` passed three workflows but failed a numeric/framing regression assertion under Python 3.15.2. [That failed run](ci-grade-checkpoint.json) remains distinct from subsequent validation; the regression now includes the supplied input and result in its failure diagnostic.

A focused separate agent reproduced the same failure signature with the supported standard-library Decimal fallback. An extreme exponent on an exact zero is accepted there but refused by the C backend. The test had demanded the C backend's refusal, although a completed zero is also a correct failing assessment. The [repaired control and both backend receipts](outcome-controls/README.md#check-meaning-across-supported-number-backends) specify those legal outcomes without changing the production decoder or relaxing any unequivocally invalid-grade check.

The [diagnostic hosted run](https://github.com/adewale/testing-best-practices/actions/runs/46244188872) then identified that exact input and its completed zero result, exit 1. Its [assertion output](outcome-controls/hosted-exact-zero-diagnostic.log) confirms the input and result; the hosted Decimal implementation itself was not inspected. The complete local non-model gate subsequently passed on Python 3.15.2 as well. Both backends also passed all twelve focused response controls. Final hosted validation belongs to the PR's actual final head, not these failed checkpoints.

The separate Agentic Mermaid repair has its own base, patch, red/green producer controls and runtime evidence. Its 342 affected tests and 281 bounded route comparisons do not qualify full-corpus performance. Existing Mermaid PR626 provides additional state-audit lessons with separate authorship and evidence; see [its source context](MERMAID-CONTEXT.md).

## Portfolio application

The two-year inventory enrolled 67 of 92 owned repositories using creation, pushes or updated pull requests since 29 November 2024. Each enrolled repository received its own Astra 6.2 Max reviewer. Local product code or repository checks ran in 65; the remaining reports describe their static or design scope. The coordinator checked 729 opened source paths and 893 pinned line spans. The source snapshot is 29 November 2026 at 07:16:51 UTC; the final head comparison records Mermaid's later main separately.

The [public packet](../state-portfolio-audit-2026-11-29/README.md) contains all 61 public reports, including 96 witnessed records, five candidates, one design improvement and two scoped no-finding records. Six private reports and their source evidence remain outside Git. Public findings include 18 mechanisms repeated from the dated prior audit and 14 related cases. The 70 remaining substantive records have no specific historical match recorded; they are not a measured novelty count. Forks can share implementations and each review selected bounded paths.

The source runs sharpened the guide's questions about atomic publication, cleanup ownership, queue merge laws, retry authority, whole-pipeline completion, budget admission at dispatch and synchronous callback re-entry. The actual Everystate engine explored selected small alias, session, publication and writer-ownership models. The method was applied across the portfolio; the engine did not verify every repository. A model-checked proposed repair remains a proposal until implemented and exercised through its real owner. This application used evolving guidance and worked examples, so it does not establish an improvement in autonomous discovery or superiority over OpenClaw.
