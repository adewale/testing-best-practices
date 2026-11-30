# Public portfolio findings

61 of 61 enrolled projects have a verified report. Reviewers opened 1108 pinned default-branch files and recorded 360 check entries. 60 projects have a local target-behavior receipt. Inventory-only shell reads and hosted job records are accounted for separately.

| Observation | Count | Interpretation |
|---|---:|---|
| Witnessed product defects | 41 | An ordinary input, command or documented decision produced the wrong outcome in the stated environment. 1 of these were witnessed only on a frozen open PR head. |
| Witnessed test gaps | 47 | An existing check missed a relevant defect, rejected an allowed change or gave the wrong assurance through its routing. |
| Test gaps with an observed missed fault | 41 | The cited test or checker stayed green on a specific wrong behavior. A sibling can still catch it. |
| Checks that rejected a permitted change | 15 | An independent contract or runtime accepted the alternative. This can also be a test gap or a defect in a grader. |
| Retain decisions | 54 | A named existing check protects a distinct contract. |
| Retain decisions with a positive control | 52 | The reviewed check has a separately recorded positive-control observation. |
| Source-inferred decisions | 0 | No witness is claimed beyond source inspection for these recorded decisions. |
| Projects with no maintained behavioral test scope | 2 | Product lifecycle and repository ownership support the result. A build-routing control can still establish the configured command’s exit behavior. |

These rows describe different questions. A seeded false negative and a false positive can belong to the same test, and two independent outcomes can occur in one repository. Counts describe the deliberately sampled owners.

Across these reports, 60 projects have separately recorded fault and allowed-variation check entries. Individual receipts give the selected command, its baseline, the expectation and the observed outcome.

Among adverse decisions, 18 are known replays, 34 concern related mechanisms and 36 are unmatched in the inspected history. Unmatched records have no claim to first discovery. Previously reported behavior outside the current sample has unverified current status. [Prior findings](PRIOR.md)

[Project-by-project results](INDEX.md) · [Proposed pull requests](QUEUE.md) · [Source and sampling method](METHOD.md)

## Proposed order of work

Start with changes where the witness showed an incorrect persistent result, a publication error or a misleading success at an operational boundary. The next group repairs observable behavior or improves an existing decision. The order reflects the sampled evidence and the cost of leaving the behavior in place. [All proposed actions](QUEUE.md)

| Order | Project and owner | Proposed PR and acceptance | Independent checks to retain |
|---|---|---|---|
| First | [bobbin](projects/bobbin.md) · Rollback plan and generated restore process | **Propagate rollback import failures and verify complete restore plans.** An early failed import must produce a nonzero process exit. Every exported table must appear in the plan. | Keep dependency-order constraints, a second valid order and independent verification of restored rows. |
| First | [pda](projects/pda.md) · Dependency candidate selector and trial preparation | **Make the dependency dry run verify candidate compatibility and preparation.** A failed manifest write stops the trial. A downstream command must observe the version reported for a successful trial. Add major-zero caret examples. | Keep the real manifest read at command handoff, the newest-compatible release check, and independent install/typecheck results. |
| First | [small-app-gardener](projects/small-app-gardener.md) · Garden link collector and refresh job | **Preserve eligible Garden links and validate the snapshot before publication.** Single- and double-quoted links yield the same membership. A true removal changes membership. Publication only runs after the existing snapshot check passes. | Keep committed artifact consistency and an independently enumerated collection boundary. |
| First | [sunrise](projects/sunrise.md) · Queue completion record and durable action ID | **Make queue completion idempotent and attach evidence to the persisted action.** Redelivery leaves a second change pending. Updating and resolving an action leaves no detached evidence. | Keep the queue acknowledgement, retry accounting and independent D1 joins for both ordinary and repeated deliveries. |
| Next | [keyboardia](projects/keyboardia.md) · MIDI encoder channel mapping | **Route MIDI programs to their notes and verify documented percussion pitches.** Decode emitted bytes in both track orders and confirm instrument program and notes address the same channel. Compare percussion pitches with literal mapping values. | Keep browser download and Worker handoff, which exercise a separate transport boundary. |
| Next | [olsen](projects/olsen.md) · Catalog reader and public thumbnail command | **Export the requested catalog thumbnail through the CLI.** From an existing catalog with distinguishable rows, export the requested image and size and compare file bytes with that row. | Keep the viewer fallback-order and size-validation checks. |
| Next | [olsen](projects/olsen.md) · Shared orientation stage and small-image fallback | **Correct EXIF thumbnail orientation at regular and original sizes.** Labeled image landmarks match all eight documented orientations. A small rotated image retains the appropriate natural dimensions. | Keep no-upscale and encoded raster read-back checks. |

The complete queue distinguishes new PRs, amendments to existing PRs and deferred work. The E24 and E47 grader repairs are already implemented in testing-best-practices PR #41. The corrected commit passed all five hosted check records. Its project report links the failed initial run, repaired checks and verified head. [Project evidence](projects/testing-best-practices.md)

## Construction and independent checks

A PDA trial can carry the prepared candidate forward, and a Trident report can carry the selected repeat. Both changes remove a second opportunity to choose a different input. The written manifest, emitted MIDI bytes, restored database rows and published page each cross a separate boundary where an independent observation can still catch a failure.

| Owned behavior | Make inconsistent states harder to produce | Independent proof to keep |
|---|---|---|
| [Atlas phase counts](projects/atlas.md) | Derive the introduction and ruler counts from the same classification, including the explicit unknown category. | The independent data count found 15 unknown elements. The browser test caught disconnected grid updates. |
| [PDA upgrade trials](projects/pda.md) | Admit downstream checks only after preparation succeeds, and bind the report to the candidate actually prepared. | Use a real failing write, inspect the manifest at the command handoff and qualify which provider operations were doubled. |
| [Trident family reports](projects/trident.md) | Carry the identity of the repeat chosen for ranking into the family breakdown. Re-selecting it under a different rule produced contradictory percentages. | Retain campaign coverage, an independent per-family tally and snapshot freshness. All 51 published lanes selected the same repeat in the frozen release. |
| [GeistFabrik migrations](projects/geist_fabrik.md) | Make the migration transaction own the write reservation and the schema own index order. | A competing connection observes the lock. Reopening the database checks column order and historical records. Both SQL spellings acquired the lock. |
| [Slide-maker contrast](projects/slide-maker.md) | Preserve opacity when converting color tokens to luminance. The static and rendered checkers both accepted translucent text at 2.81:1 on the sampled opaque background. | A pixel sample and an equivalent opaque color exposed the shared mistake. Retain the browser checks for real element styles, font size, cascade and viewport. |
| [Rayner size budgets](projects/rayner.md) | A unit conversion can have one implementation. | Raw and gzip limits constrain different artifacts. A true UTF-8 measurement and gzip size remain separate checks. |

## Improvements to the skill and its tools

1. **Grade the effect of a test and accept valid encodings.** E47 awarded credit when a candidate compared the pre-save object with itself. E24 rejected block YAML even though the JSON and YAML tests both caught the field rename. Keep healthy inputs, credible faults and permitted aliases on the public scorer route. [Project evidence](projects/testing-best-practices.md)
2. **Distinguish inputs that two selection rules would otherwise share.** Give two campaign repeats opposite rankings, or give the trial a requested manifest different from the one actually observed. These compact controls detect attribution errors that a valid-looking final table can hide. [Trident](projects/trident.md) · [PDA](projects/pda.md)
3. **Pair real effects with nearby accepted alternatives.** The same SQLite-backed read-back distinguished a lost voice preference from an SQL capitalization change. A second connection separated write reservation from its SQL spelling. These are worked controls for the existing guidance on independent oracles. [Tasche](projects/tasche.md) · [GeistFabrik](projects/geist_fabrik.md)
4. **Verify a claimed PR overlap at its frozen code owner.** A broad refactor and an existing PR title shared the harness module. Direct Git-blob inspection showed the health function was absent from the frozen refactor tip while another PR retained it unchanged. Store the owner, commit and inspected path when classifying proposals. [Project evidence](projects/skill-eval-harness.md)
5. **Observe side effects before accepting an exit code.** Demoscene returned failure after a seeded ordering error still requested publication. Sunrise showed how a redelivery could advance completion while work remained pending. Keep the offline publish spy, persistent job state and an accepted equivalent batch partition as separate boundary observations. [Demoscene](projects/demoscene.md) · [Sunrise](projects/sunrise.md)
6. **Prove that each experimental condition still changes its intended file.** After directions moved from the entry into a reference, the released harness could remove the whole reference but could no longer remove the original section or list item alone. Its native materializer and all 14 frozen PR heads confirmed that boundary. Archive the earlier conditions and preserve their original meaning. The upstream proposal adds a validated reference-file target. [Project evidence](projects/skill-eval-harness.md)

The portfolio supplied known and purposefully selected cases. A separately frozen comparison scored three unseen cases under each of three conditions. Its small sample and disputed capped finding limit the conclusions. [Unseen comparison](https://github.com/adewale/testing-best-practices/blob/5e04320f5a371eea8412be541f7dfb559057dbf1/research/unseen-comparison-2026-11-30/RESULTS.md) · [Skill content comparison](https://github.com/adewale/testing-best-practices/blob/5e04320f5a371eea8412be541f7dfb559057dbf1/research/unseen-comparison-2026-11-30/CONTENT-COMPARISON.md) · [Historic larger-suite replays](REPLAY-HISTORY.md)
