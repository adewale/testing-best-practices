# adewale/skill-eval-harness

The model-free manifest audit can fail CI by claiming an echoed prompt passed every required check. It omits mandatory qualitative judges when deciding which cases it can assess. On the same case, the public grader awarded the correct answer 2/2 and the echo 1/2. A scratch repair cleared the false finding for both gate and critical judges and preserved the genuine text-only finding. A separate materializer check found that moving the same guidance into a referenced Markdown file makes its individual section or list item unavailable as an experimental treatment.

Frozen default branch `main` at [`64bc5b2bbc59`](https://github.com/adewale/skill-eval-harness/tree/64bc5b2bbc59e439b403bfc1c25af567783a7c82).

## Reviewed scope

The frozen tree contains 226 blobs and 56 tests/test_*.py modules. This review followed the top-level, single-turn null-answer finding from declared assertion severity through audit-manifest, the named CI gate and a separate judge/grade comparison. Local execution covered the 17 tests in test_eval_health.py and one grading regression. The statistical, runner and release suites were outside this sample. A coordinator follow-up also examined three focused native materializer tests, a local root-to-reference fixture and the implementation at all fourteen frozen open PR heads. No model trial or causal effect was estimated.

**Native eval-health and grading tests** — .github/workflows/ci.yml:43 runs python -m unittest discover tests -v on pushes to main and pull requests, on Ubuntu with Python 3.10, 3.11 and 3.12. The local selection ran test_eval_health.py and test_p2_soft_judge_failure_leaves_combined_rate.

All three Python jobs and the separate Windows text-contract job succeeded at the frozen SHA in main push run 42037843420 on November 5. The newer November 26 main run 45832090941 was Dependabot. Both local test commands exited 0 on Python 3.12.14 with PyYAML 6.0.3 and regex 2026.7.19.

**Public evaluation and CI gate commands** — audit-manifest --fail-on null-answer-passes, judge --judge-cmd and grade --judge-results, invoked as new processes through the pyproject.toml:37 entry module.

Local replay on the frozen checkout used five manifests and an offline judge. All five expected outcomes were also replayed on an isolated candidate. No separate CI receipt exists in the reviewed data for these custom fixtures.

**Ablation materialization** — tests/test_ablations.py:137, tests/test_ablations.py:155 and tests/test_ablations.py:170 exercise root section/list removal and whole-reference removal. The fixture calls materialize_ablation after validate_manifest.

The three existing tests passed locally. The follow-up captured six current materializer outcomes and reviewed the actual section/list operation owner in all 14 frozen open PR tips.

## Findings and retained proof

### The manifest audit declares an echo passed a required judge it never ran

Only cases whose gate and critical assertions can all run on answer text alone qualify for the model-free null-answer check. A soft judge may coexist with an eligible text gate.

skill_benchmark.py:20453 drops every qualitative assertion before comparing the number of runnable text checks with the number of gates at skill_benchmark.py:20466. tests/test_eval_health.py:266 exercises a regex-only echo. In the mixed case, the regex recognized the parcel ID in both answers. The mandatory judge accepted the answer giving 42 items and rejected the echo of the question about 6 boxes of 7. The public grade reported complete scores of 2/2 and 1/2. The audit nevertheless counted the echo as examined, emitted the required null-answer-passes finding and exited 1 for both gate and critical judges. The reproducer changes only the judge's severity between its mandatory and soft controls.

Expected behavior comes from docs/commands.md:410 defines eligibility and the reported counts. docs/gating-ci-on-evals.md:141 defines the exit code for a named finding. tests/test_grading.py:1139 independently pins a failed soft judge and a failed gate judge to combined rates of 1.0 and 0.5 respectively.

Use all effective mandatory assertions to decide null-answer eligibility. Extend KnownAnswerTests with the gate, critical and soft variants and assert the known-answer count, finding kind and named CLI exit. Keep the independent reference-answer and all-text checks.

History comparison — related mechanism — Merged PR #100 introduced the known_answer_check function and enrollment for eval health. The verified base has no such function, and its head contains the new owner. The present result concerns the mandatory qualitative-check branch of that same health check, which the earlier catalogue did not report. November 26 skill-eval-harness-01 concerned JSON type equality, -02 concerned the detector fixtures accepting missing telemetry, and -03 concerned an example citation grader accepting copied instructions. Here a missing mandatory criterion causes the manifest audit to accuse a functioning grader. The November 29 trace-import and interrupted-replacement findings concerned artifact publication.

Evidence classification — witnessed, product behavior, rejected allowed change.

[docs/gating-ci-on-evals.md L141](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/gating-ci-on-evals.md#L141) [tests/test_eval_health.py L266](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/tests/test_eval_health.py#L266) [tests/test_grading.py L1139](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/tests/test_grading.py#L1139) [skill_benchmark.py L20453](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L20453) [skill_benchmark.py L20466](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L20466) [docs/commands.md L410](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/commands.md#L410)

### The command judge preserves child failure and the grader defers that verdict

A judge process that writes syntactically valid verdict JSON and exits unsuccessfully supplies an incomplete observation.

The local child wrote the same valid verdict JSON as its successful control and then exited 7. The public judge command exited 0 after writing two diagnostic rows. Each preserved returncode 7, marked the observation incomplete and set availability to partial. Public grade exited 0 and marked both grades partial with one deferred judge per answer. When the child exited 0, the two complete qualitative decisions reached the graded rows.

Expected behavior comes from skill_benchmark.py:12375 records the child status, skill_benchmark.py:12716 attaches completion and availability, and skill_benchmark.py:14774 reports deferred judge tasks and partial grading.

Retain the distinction between per-judge process status, command completion and grade availability when repairing the manifest audit.

History comparison — no finding. The process-status control passed. The November 29 report examined a separate process-lifecycle boundary in run publication.

Evidence classification — retained, positive control.

[skill_benchmark.py L12375](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L12375) [skill_benchmark.py L12716](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L12716) [skill_benchmark.py L14774](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L14774)

### A section or list treatment cannot follow instructions into a referenced Markdown file

An author moved previously measurable instructions from the entry into a bundled reference. Keeping that experimental question requires editing the same selected content while retaining the router and all other skill content. This is an upstream capability request. The current spec documents entry-only instruction edits and full-reference operations.

skill_benchmark.py:3004 reads main_file. skill_benchmark.py:3014 and skill_benchmark.py:3016 write section/list operations there. The same fixture heading and list rule materialized in the root entry, then both raised section not found after moving into a normal reference. skill_benchmark.py:2980 rejects a reference used as an undeclared skill root. The documented whole-reference treatment removed the named file and preserved the router and sibling. The native tests for these three supported forms passed. At all 14 frozen PR heads the two resolver operations are identical to frozen main.

Expected behavior comes from docs/skill-ablation-spec.md:148 defines section and list-item targets. docs/skill-ablation-spec.md:151 describes a separate whole-reference operation. The real consumer archived its nine earlier fine-grained conditions after moving the entry guidance and uses two independently materializable conditions.

Extend the validated content target with an optional file relative to the declared skill root. Keep the current root target as the default. Carry source file and selector into the effect record. A packet should prove that only the intended subsection changed, with existing root-membership, disjointness and containment checks retained.

History comparison — related mechanism. Merged PR #20 introduced materialized skill ablations. Its reviewed feature and the November 26 skill-eval-harness-01 through -03 findings do not establish support for reference subsections. This follow-up records the capability boundary observed during the November 30 consumer routing change. Prior fine-grained results stay attached to the original conditions.

Evidence classification — witnessed, construction.

[docs/skill-ablation-spec.md L148](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/skill-ablation-spec.md#L148) [docs/skill-ablation-spec.md L151](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/skill-ablation-spec.md#L151) [skill_benchmark.py L3004](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L3004) [skill_benchmark.py L3014](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L3014) [skill_benchmark.py L3016](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L3016) [skill_benchmark.py L2980](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L2980)

## Executed checks

**Baseline** — 17 eval-health tests and one focused grading test passed, each command exit 0. The text-only case requiring both ID and total rejected the echo and the named audit gate exited 0.

```text
From evidence/public/skill-eval-harness run PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/current-eval-audit-deps python3 -B replay.py. It copies frozen runtime modules and runs python -m unittest discover -s tests -p test_eval_health.py -v and python -m unittest discover -s tests -p test_grading.py -k test_p2_soft_judge_failure_leaves_combined_rate -v.
```

**Fault** — Removing the total check makes an ID-only case accept the echo. The audit correctly counted one case and exited 1. Requiring the calculation through a gate or critical judge should instead exclude the case from model-free echo testing. Both incorrectly counted one and exited 1, naming null-answer-passes.

```text
replay.py, all-text-echo-passes and mixed-gate/mixed-critical fixtures. Each invokes python skill_benchmark.py audit-manifest MANIFEST --fail-on null-answer-passes --out audit.json.
```

**Allowed** — A soft judge correctly leaves the ID-only mandatory check eligible, so the named audit gate exits 1. On the mixed mandatory case the correct response and the prompt echo earned complete scores of 2/2 and 1/2. The judge and grade commands each exited 0.

```text
replay.py, soft-judge and mixed-gate fixtures. It runs python skill_benchmark.py judge MANIFEST --runs RUNS --judge-cmd LOCAL_JUDGE --out VERDICTS and python skill_benchmark.py grade MANIFEST --runs RUNS --judge-results VERDICTS --out GRADES.
```

**Control** — The child wrote valid verdict JSON and exited 7. Both judge rows preserved 7 and partial observation. Both grade rows deferred one judge and marked the remaining one-check score partial. Both outer commands exited 0.

```text
replay.py, the same mixed-gate judge/grade sequence with --judge failed on its local child.
```

**Control** — Both selected test commands passed again. The gate and critical mixed cases each recorded zero null answers checked, no finding and exit 0. The genuine text-only and soft-judge findings retained exit 1. All five expected count, finding and exit combinations matched. The replay process exited 0.

```text
From evidence/public/skill-eval-harness run PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/current-eval-audit-deps python3 -B replay.py --candidate. The candidate removes the objective-only filter in a temporary copy.
```

**Baseline** — Exit 0. All three native tests passed in 0.026s.

```text
With the pinned source and tests on PYTHONPATH plus /tmp/current-eval-audit-deps, python3 -B -m unittest -v test_ablations.SkillAblationTests.test_section_removal_is_fence_aware test_ablations.SkillAblationTests.test_list_item_removal test_ablations.SkillAblationTests.test_reference_content_deletes_file_keeps_pointer
```

**Control** — Exit 0 for six checked treatment outcomes. Two entry-file operations succeeded. Both could no longer select the relocated guidance, an undeclared reference-as-root failed membership, and full-reference removal kept the router and sibling.

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/current-eval-audit-deps python3 -B evidence/public/skill-eval-harness/reference-section.py
```

## Invariant owner and independent checks

known_answer_check owns enrollment. It can derive the complete mandatory set once using assertion_severity, then run a null check only if each member belongs to KNOWN_ANSWER_ASSERTIONS. The deterministic subset remains available for reference-answer checks. Retain independent runtime judge availability and CI policy checks because the manifest cannot establish how a later child process will exit. ValidatedAblation.validate owns root membership and disjointness. Resolve a section or list against a declared relative content file once, then record that file and selector in typed materialization provenance alongside parent and edited tree identities. Keep an independent file-by-file diff and native manifest-to-materialized-arm check.

## Proposed pull requests

### Create · Count mandatory qualitative checks when deciding whether to audit a prompt echo

Pair the small change to known_answer_check with public audit regressions. Require zero checked and exit 0 for gate and critical judges, preserve the soft-judge and all-text positives, and keep the correct grader score for the actual echo.

All 14 frozen open PR scopes were checked. #82 retains the same known_answer_check function and its mandatory-check selector. At the frozen tips of #85, #86, #87, #92, #93, #94, #95 and #96, the current selector was absent from the inspected top-level CLI, audit and health modules. #95 extracts other audit functions into eval_audits.py. Its PR description does not establish where this specific current function will live after integration. No open change identified this eligibility correction. Reconcile the owning path after the overlapping refactors.

### Create · Allow validated section and list-item treatments inside a skill reference

Add a bounded content-file selector within a declared skill root. Materialize equivalent entry and reference cases, preserve the canonical parent-tree identity and verify the exact intended deletion as well as unchanged router, siblings and other roots. A whole-reference treatment remains a separate supported condition.

All 14 frozen PR resolver bodies were inspected. #92, #93, #94, #95 and #96 move the resolver into skill_ablations.py with its main-file-only section/list operations intact. #82, #85, #86 and #87 retain those operations in skill_benchmark.py. #85 also changes tests/test_ablations.py. None of the 14 resolves a partial reference edit. Reconcile the module location when integrating the feature.

## Limits

- The public replay used a deterministic arithmetic judge and local answer files. It establishes qualifier selection and process handling for a single-turn case with top-level assertions. Provider behavior, multi-turn enrollment, release checks and the full local test suite were outside the sample.

## Tooling observation

For a model-free checker that claims every criterion passed, compare the number of mandatory criteria declared with the number the checker could actually execute. Here every individually executed criterion returned the right outcome while an omitted criterion reversed the CI decision. After relocating guidance, materialize every declared experiment and examine the exact altered files. Archive treatments whose old granularity is unavailable, with their original evidence and names. A full-reference removal estimates a different intervention.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/.github/workflows/ci.yml) | `f206f4cb3f86b8be7182996bb53d43d4ce5d1561` |
| [CONTRIBUTING.md](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/CONTRIBUTING.md) | `4ae28558161937ffd3da10f9c29f547549ec4fc2` |
| [pyproject.toml](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/pyproject.toml) | `233b3fd5b8fe278ec07441f49c63037c957306a9` |
| [docs/commands.md](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/commands.md) | `d10ffa119e25f7d51ca27dfe0ff10f3afb75798f` |
| [docs/authoring-evals.md](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/authoring-evals.md) | `6e3f74a735d315d1bcb4bf1b5f9bc6d570c32c05` |
| [docs/gating-ci-on-evals.md](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/gating-ci-on-evals.md) | `80670298a9a82b3e5613f71a7ff052aecdc723a8` |
| [skill_benchmark.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py) | `8b402870d791099b2a32e90668dc79037cd7f09b` |
| [gate_policy.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/gate_policy.py) | `ba20e9e8db132158f7bbcf12235a85e023524ba9` |
| [tests/helpers.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/tests/helpers.py) | `ad0a49213deadaee9957684b828b36822c4f6218` |
| [tests/test_eval_health.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/tests/test_eval_health.py) | `8a46c186cbb366a71dc87cea67d86f9733071d32` |
| [tests/test_grading.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/tests/test_grading.py) | `c550f9e8834d403cbace06beed8a7d8e29386a70` |
| [tests/test_confidence_floor.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/tests/test_confidence_floor.py) | `3ccd7f0fba2737ec1020cce0c4e0471118e3aaca` |
| [ablation_model.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/ablation_model.py) | `c1d1b0cf9f5b5cdae55d1093faedffadf2f78827` |
| [docs/skill-ablation-spec.md](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/docs/skill-ablation-spec.md) | `a50f8a6a47b151e5cc42bd9f4da11cc7860273b9` |
| [tests/test_ablations.py](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/tests/test_ablations.py) | `dbd459167f07be87d4b84db4d0b42994afd8b267` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [candidate.log](../evidence/skill-eval-harness/candidate.log) | `a3bde8ffcbfeb1cc90afae8fcd6efba33c1e46127c483ff8e63d84eefa4fc143` |
| [frozen-pr-owner.json](../evidence/skill-eval-harness/frozen-pr-owner.json) | `86f21b24ea55f250549bce40bbfe7c2a084a79a521ec19acd72ccc99e9f60d62` |
| [historical-pr100.json](../evidence/skill-eval-harness/historical-pr100.json) | `aefa1e91ef54af86a4eabeeeb0ed15c04a8fa87a39da332e7aec9047f51d94ff` |
| [reference-section-pr-heads.json](../evidence/skill-eval-harness/reference-section-pr-heads.json) | `c7895195ac8b307ac37ba2d3b6e6f5179efd23640ba06f060cc362c5c89bc27e` |
| [reference-section.json](../evidence/skill-eval-harness/reference-section.json) | `88aaf8ee15b5dbe31dcb2f331be5721b8716fe4f2238436c8632291da2b16dcd` |
| [reference-section.py](../evidence/skill-eval-harness/reference-section.py) | `430144cdefc4c4bf92e640fda7367219f777ca3221e5ae0b82cb3da916999985` |
| [replay.log](../evidence/skill-eval-harness/replay.log) | `acbfba4ca7e0a5849d21b417dbbcc9c9805e29fb4041df9dcebf2b2a2a87c34c` |
| [replay.py](../evidence/skill-eval-harness/replay.py) | `f7f9a0c287458e38c2c368afc8f099ce4d2deb2eb65efcc531fa140f450f53ef` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in /. - Update #1732731259](https://github.com/adewale/skill-eval-harness/actions/runs/45832090941) | dynamic | success |
| [github_actions in /. - Update #1716588414](https://github.com/adewale/skill-eval-harness/actions/runs/44536463817) | dynamic | success |
| [github_actions in /. - Update #1698449317](https://github.com/adewale/skill-eval-harness/actions/runs/43230175140) | dynamic | success |
| [github_actions in /. - Update #1683222702](https://github.com/adewale/skill-eval-harness/actions/runs/42037861236) | dynamic | success |
| [github_actions in /. - Update #1683222651](https://github.com/adewale/skill-eval-harness/actions/runs/42037857206) | dynamic | success |
| [CI](https://github.com/adewale/skill-eval-harness/actions/runs/42037843420) | push | success |
| [Action pinning](https://github.com/adewale/skill-eval-harness/actions/runs/42037843685) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#5 Add script assertions, leakage lint, and judge command backend](https://github.com/adewale/skill-eval-harness/pull/5) | `skill_benchmark.py` |
| [#7 Improve README and repo contribution surfaces](https://github.com/adewale/skill-eval-harness/pull/7) | `skill_benchmark.py` |
| [#8 Implement trace-aware eval harness slice](https://github.com/adewale/skill-eval-harness/pull/8) | `skill_benchmark.py` |
| [#9 Ground trace runners and process assertions](https://github.com/adewale/skill-eval-harness/pull/9) | `skill_benchmark.py` |
| [#20 Materialized skill ablations + trustworthy-measurement harness (Claude runner, judge dimension, readiness gate)](https://github.com/adewale/skill-eval-harness/pull/20) | `skill_benchmark.py` |
| [#24 Add follow-up features 1, 2, 5, 6, 8: ablation significance, judge alignment, reliability, tool taxonomy, error analysis](https://github.com/adewale/skill-eval-harness/pull/24) | `skill_benchmark.py` |
| [#25 Trustworthy-measurement expansion: external-review gaps (G1–G6), contamination + judge-robustness probes, tool-using judge, and audit hardening](https://github.com/adewale/skill-eval-harness/pull/25) | `skill_benchmark.py` |
| [#28 Add Codex trigger-matrix parity and agent capability registry](https://github.com/adewale/skill-eval-harness/pull/28) | `skill_benchmark.py` |
| [#30 Consolidate answer-runner output onto one RunnerOutcome writer](https://github.com/adewale/skill-eval-harness/pull/30) | `skill_benchmark.py` |
| [#33 Closed](https://github.com/adewale/skill-eval-harness/pull/33) | `skill_benchmark.py` |
| [#39 Make telemetry availability explicit](https://github.com/adewale/skill-eval-harness/pull/39) | `skill_benchmark.py` |
| [#46 Fix Codex home cleanup races](https://github.com/adewale/skill-eval-harness/pull/46) | `skill_benchmark.py` |
| [#47 Validate the Jetty adapter against production and fix the mock-reality drift](https://github.com/adewale/skill-eval-harness/pull/47) | `skill_benchmark.py` |
| [#68 Make the central CLI type-clean under ty](https://github.com/adewale/skill-eval-harness/pull/68) | `skill_benchmark.py` |
| [#72 Automatically type-check every project module](https://github.com/adewale/skill-eval-harness/pull/72) | `skill_benchmark.py` |
| [#89 Split skill_benchmark.py into subsystem modules behind the CLI](https://github.com/adewale/skill-eval-harness/pull/89) | `skill_benchmark.py` |
| [#91 Guard module boundaries before splitting skill_benchmark.py](https://github.com/adewale/skill-eval-harness/pull/91) | `skill_benchmark.py` |
| [#92 Split out the harness foundations from skill_benchmark.py](https://github.com/adewale/skill-eval-harness/pull/92) | `skill_benchmark.py` |
| [#96 Make skill_benchmark.py the CLI and narrow trigger identity to what runs load](https://github.com/adewale/skill-eval-harness/pull/96) | `skill_benchmark.py` |
| [#100 Rate eval health, exclude cut-off and wrong-model runs, fix harness bugs (#99)](https://github.com/adewale/skill-eval-harness/pull/100) | `tests/test_eval_health.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#103 feat(registry): add typed containment posture](https://github.com/adewale/skill-eval-harness/pull/103) | 9 |
| [#106 Verify runner behavior without pinning helper object identity](https://github.com/adewale/skill-eval-harness/pull/106) | 1 |
| [#96 Make skill_benchmark.py the CLI and narrow trigger identity to what runs load](https://github.com/adewale/skill-eval-harness/pull/96) | 16 |
| [#82 Integrate Google Antigravity (`agy`) as a native backend](https://github.com/adewale/skill-eval-harness/pull/82) | 52 |
| [#85 Plugin-eval import, runtime spend ceiling, and eval-quality review](https://github.com/adewale/skill-eval-harness/pull/85) | 164 |
| [#88 Walk the two trace-depth journeys on a demo that can carry them](https://github.com/adewale/skill-eval-harness/pull/88) | 15 |
| [#87 Derive retries from the trace protocol instead of assuming zero](https://github.com/adewale/skill-eval-harness/pull/87) | 11 |
| [#95 Split out statistics, reports, and the commands built on them](https://github.com/adewale/skill-eval-harness/pull/95) | 13 |
| [#94 Split out grading and judging](https://github.com/adewale/skill-eval-harness/pull/94) | 15 |
| [#93 Split out traces, run artifacts, and the runners](https://github.com/adewale/skill-eval-harness/pull/93) | 19 |
| [#92 Split out the harness foundations from skill_benchmark.py](https://github.com/adewale/skill-eval-harness/pull/92) | 21 |
| [#91 Guard module boundaries before splitting skill_benchmark.py](https://github.com/adewale/skill-eval-harness/pull/91) | 10 |
| [#90 Give post-0.6.0 upgrade notes their own section](https://github.com/adewale/skill-eval-harness/pull/90) | 2 |
| [#86 Fault cases for skill evals: tool_faults, tool bridge, conservation law, demo](https://github.com/adewale/skill-eval-harness/pull/86) | 21 |
