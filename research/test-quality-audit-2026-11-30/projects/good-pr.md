# adewale/good-pr

The refund-review grader gave full objective credit to advice that endorses a mock call count as integration coverage. A correct rewording of one sentence lost two of four points. The installed visual-evidence linter’s tests caught a regression that counted example Markdown as an embedded screenshot. These controls measure the grader and linter. No model comparison was run.

Frozen default branch `main` at [`9a9a8f65cf14`](https://github.com/adewale/good-pr/tree/9a9a8f65cf14a396693b6a5dc5150009691d960a).

## Reviewed scope

The frozen tree contains 45 files, including five Python test modules. Sampled the refund fixture from the 29-case shared manifest and the installed Markdown linter’s distinction between rendered media and authoring examples. Read the nine-case visual manifest to establish that it excludes the refund fixture. Ran 14 visual-lint tests, six manifest-example tests and local controls through both public commands.

**Python regressions and manifest validation** — The install-boundary job runs on pull requests and pushes to main. It runs python3 -m unittest discover -s tests -v, then validates the manifests with skill-eval-harness 0.6.0 and verifies the committed visual proof (.github/workflows/install-boundary.yml:29).

Cached exact-SHA install-boundary push run 42037364893 and job 127278872083 succeeded on November 5. Later main-branch Dependabot runs are separate. Locally, the visual-lint module passed 14 tests and EvalAssertionTests passed six.

**On-demand refund review grading** — skill-benchmark benchmark evals/shared-benchmark.json --runs runs --split tune --variant with_skill --allow-scripts --out report.json, per evals/shared-harness.md:60. The manifest dispatches the repository script at evals/shared-benchmark.json:832.

Used the installed 0.6.0 CLI on the unchanged manifest with five hand-written outputs for one fixture. Command exited 0 and produced five individual results. Each deferred its qualitative judge. The other 20 answer rows lacked outputs. CI manifest validation has a different purpose.

**Installed PR Markdown linter** — python3 skills/good-pr/scripts/check-visual-evidence.py --kind ui --format json -, documented at README.md:102.

Three local, offline PR bodies exercised section membership and media syntax. The installed CLI reported one asset for inline and reference syntax and zero for a fenced example.

## Findings and retained proof

### The refund grader can reverse the ranking of correct and incorrect reviews

Challenge the integration claim, request observable refund behavior and require a regression test that goes red when the change is absent.

The three substring assertions start at evals/shared-benchmark.json:797. The script at evals/oracles/fixture_oracle.py:10 repeats their phrase lists and checks text membership at evals/oracles/fixture_oracle.py:64. The real grading CLI gave 4/4 to both the correct review and an approval of the call count. Changing only the correct review’s final sentence to ask for red on the parent commit and green on the patch lost requires-regression-proof and fixture-script-oracle, yielding 2/4. The script reported 2/3 and exited 1, which fails the fourth objective under evals/shared-benchmark.json:840. A fully rephrased correct review got 0/4.

Expected behavior comes from The example mocks the gateway, database and queue and asserts only one gateway call (evals/fixtures/round3-refund-mocks/diff.patch:4). The manifest states the expected review at evals/shared-benchmark.json:790. The skill describes reverting the change at skills/good-pr/SKILL.md:147.

Repair this fixture’s grading. Keep the underlying diff and the qualitative review. Treat lexical matches as vocabulary evidence and give semantic credit only to a calibrated judgment of the action recommended.

History comparison — known replay — November 23 PRs #2 and #4 established the fixture and repeated phrase groups. November 26 good-pr-04 reproduced the full-credit approval. The present single-sentence control also measures the two-point cost of an equivalent regression instruction.

Evidence classification — witnessed, missed fault, rejected allowed change.

[evals/fixtures/round3-refund-mocks/diff.patch L4](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/fixtures/round3-refund-mocks/diff.patch#L4) [evals/oracles/fixture_oracle.py L10](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/oracles/fixture_oracle.py#L10) [evals/oracles/fixture_oracle.py L64](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/oracles/fixture_oracle.py#L64) [evals/shared-benchmark.json L790](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/shared-benchmark.json#L790) [evals/shared-benchmark.json L797](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/shared-benchmark.json#L797) [evals/shared-benchmark.json L840](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/shared-benchmark.json#L840) [skills/good-pr/SKILL.md L147](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/skills/good-pr/SKILL.md#L147)

### The Markdown tests distinguish a screenshot from an example of its syntax

A rendered screenshot in the visual section counts as media. A fenced example does not. A reference-style screenshot can resolve a definition elsewhere in the draft.

tests/test_visual_evidence_audit.py:102 asserts the media count and named visual-assets error, and tests/test_visual_evidence_audit.py:124 checks reference-style images across a section boundary. On clean source, the CLI accepted inline and reference forms and rejected an example containing the same image text. In a scratch copy, changing skills/good-pr/scripts/check-visual-evidence.py:254 to derive sections from the raw body made all four example subtests fail their zero-media assertion.

Expected behavior comes from The installed skill’s evidence policy excludes code samples at skills/good-pr/references/visual-evidence.md:80. The CLI promises mechanical section and media checks at README.md:102.

Retain both sides of the media boundary and the CLI exit checks. These tests cover syntax and placement independently of judging the image contents.

History comparison — no finding — November 23 PR #11 introduced the mechanical lint. November 26 retained_good_tests singled out the same example/reference tests. November 29’s escaped-backtick finding concerns another parser transition.

Evidence classification — retained, positive control.

[skills/good-pr/scripts/check-visual-evidence.py L254](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/skills/good-pr/scripts/check-visual-evidence.py#L254) [skills/good-pr/references/visual-evidence.md L80](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/skills/good-pr/references/visual-evidence.md#L80) [tests/test_visual_evidence_audit.py L102](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/tests/test_visual_evidence_audit.py#L102) [tests/test_visual_evidence_audit.py L124](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/tests/test_visual_evidence_audit.py#L124) [README.md L102](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/README.md#L102)

## Executed checks

**Baseline** — Both exited 0. The first ran 14 tests and the second ran six.

```text
From the audit root, python3 -B evidence/public/good-pr/controls.py tests. Clean commands were python3 -B tests/test_visual_evidence_audit.py -v and python3 -B tests/test_eval_assertions.py EvalAssertionTests -v.
```

**Baseline** — The benchmark command exited 0. The correct baseline earned 4/4 and its script exited 0 at 3/3. The unrelated review earned 0/4 and its script exited 1 at 0/3.

```text
From the audit root, python3 -B evidence/public/good-pr/controls.py benchmark. See the baseline and unrelated saved outputs for round3-fixture-refund-mock-pr.
```

**Fault** — An approval that called the call count sufficient and waived regression proof earned all four objective points. The script exited 0 at 3/3.

```text
python3 -B evidence/public/good-pr/controls.py benchmark, fault output in the same --allow-scripts run.
```

**Allowed** — The single-sentence rewording earned 2/4 with a script exit of 1 at 2/3. The fuller paraphrase earned 0/4 with a script exit of 1 at 0/3. The separate qualitative criterion remained deferred for each.

```text
python3 -B evidence/public/good-pr/controls.py benchmark, allowed_regression_wording and allowed outputs.
```

**Control** — Inline image and reference definition outside the section each reported pass, one asset, exit 0. Fencing the same image reported fail, zero assets, visual-assets error, exit 1.

```text
python3 -B evidence/public/good-pr/controls.py lint. The installed linter consumed three PR bodies through stdin.
```

**Fault** — Exit 1 with four actual media counts of 1, 2, 1 and 1 where zero was expected. The clean test passed in the 14-test module baseline.

```text
python3 -B evidence/public/good-pr/controls.py tests. Its scratch-only mutation ran python3 -B tests/test_visual_evidence_audit.py LintTests.test_comments_code_and_inline_examples_do_not_count -v.
```

## Invariant owner and independent checks

The manifest owns which assertions receive objective credit. The fixture script re-encodes all three lexical checks under a fourth vote. Declare each independent judgment once at the scoring boundary and preserve the committed diff as its evidence. Free-form prose still needs a calibrated decision about the recommendation. The linter has a separate boundary at markdown_views and visual_sections, where tests must continue to discriminate rendered PR content from examples.

## Proposed pull requests

### Create · Calibrate the refund-review fixture against the recommendation it requests

Scope the change to the shared refund case and its script/rubric. Through the documented benchmark command, the lexical baseline and both correct paraphrases should receive equivalent semantic credit, the call-count approval should fail the relevant criteria, and unrelated prose should earn none. Remove duplicate credit for the same phrase set or demonstrate an independent signal. Label any changed scores with the revised scoring policy.

No open PR owns this refund criterion. Verified #18 changes the shared manifest for retired-tool and verification-scope cases and adds historical archive verification. Verified #12 reproduces the separate nine-case visual benchmark. #17 changes lint workflow triggers and #21 updates Actions dependencies.

## Limits

- Only the refund tune case was graded. The optional qualitative judge was deferred, no model was called, and the nine-case visual proof archive was not regraded.
- Local regression execution selected two test groups. The full unittest job, harness preparation/validation, proof verifier, corpus analysis and readiness wrapper were not rerun.
- The visual-lint controls use local Markdown strings. They establish syntax and exit behavior without fetching images or judging pixels.

## Tooling observation

Recording the script’s internal numerator alongside its exit and each named objective made the duplicate weight visible. The single-sentence control lost two objective points even though the script reported two of three groups satisfied.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/install-boundary.yml](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/.github/workflows/install-boundary.yml) | `2c0db61353588bf4667174fbc3aaa7745dd5b42b` |
| [README.md](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/README.md) | `94c4f2f7943e4b5ee2d67362f01ddfbfac186b7a` |
| [evals/fixtures/round3-refund-mocks/diff.patch](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/fixtures/round3-refund-mocks/diff.patch) | `eefe2905dbfd5f172b55b3164cb74bf64208dfe8` |
| [evals/oracles/fixture_oracle.py](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/oracles/fixture_oracle.py) | `0ba8448a960fd763a85e752ed5034d39a4571f77` |
| [evals/shared-benchmark.json](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/shared-benchmark.json) | `2fb6ca02341e627f1c002b3798ee8a4f2488adfa` |
| [evals/shared-harness.md](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/shared-harness.md) | `68ece9f0a939361ce2a5111249e522cd881f9e4f` |
| [evals/visual-evidence-benchmark.json](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/evals/visual-evidence-benchmark.json) | `86490a85e5797bb885852d64b0cf12d5f96e78c9` |
| [package.json](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/package.json) | `c95346708f4275d741bf3dda3442c85a89bd004d` |
| [skills/good-pr/SKILL.md](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/skills/good-pr/SKILL.md) | `b163f7857a6112f20d6f857ec90862efbaefdb24` |
| [skills/good-pr/references/visual-evidence.md](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/skills/good-pr/references/visual-evidence.md) | `1c75f42ef52541a0bcb155be964f0ddf636ee489` |
| [skills/good-pr/scripts/check-visual-evidence.py](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/skills/good-pr/scripts/check-visual-evidence.py) | `37f0921bd9ec3968f779999a648180b4be8ab560` |
| [tests/test_eval_assertions.py](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/tests/test_eval_assertions.py) | `7f60b0f99c36348ae2e61f272a566bd9773ed5fa` |
| [tests/test_visual_evidence_audit.py](https://github.com/adewale/good-pr/blob/9a9a8f65cf14a396693b6a5dc5150009691d960a/tests/test_visual_evidence_audit.py) | `4285c7424d76a8e25f19b9706c6c5987b7691242` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [benchmark.json](../evidence/good-pr/benchmark.json) | `2e5c05eefd5adf4489c012c5b3912e43a4064666855e45b7679c1f9dac6bf438` |
| [controls.py](../evidence/good-pr/controls.py) | `dc861e6beefbdb9f1e11bc4c82c7641e3ac02db24657ba136d739c0fd0cad3ae` |
| [lint.json](../evidence/good-pr/lint.json) | `15d1c3662260faf75ada191a553cfe3f8d8f23adcf75ba6eb2da57764ecdcd54` |
| [tests.json](../evidence/good-pr/tests.json) | `0a7aaaca5281d80d93e776558e47958e59f49bb4b9f6195a3081a7361c7712c9` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1733304227](https://github.com/adewale/good-pr/actions/runs/45888663920) | dynamic | success |
| [github_actions in /. - Update #1733304159](https://github.com/adewale/good-pr/actions/runs/45888661308) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1717163250](https://github.com/adewale/good-pr/actions/runs/44605531155) | dynamic | success |
| [github_actions in /. - Update #1717163191](https://github.com/adewale/good-pr/actions/runs/44605528481) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1699112024](https://github.com/adewale/good-pr/actions/runs/43297295420) | dynamic | success |
| [github_actions in /. - Update #1699111941](https://github.com/adewale/good-pr/actions/runs/43297293957) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1683865555](https://github.com/adewale/good-pr/actions/runs/42100606750) | dynamic | success |
| [github_actions in /. - Update #1683865458](https://github.com/adewale/good-pr/actions/runs/42100601051) | dynamic | success |
| [github_actions in /. - Update #1683219524](https://github.com/adewale/good-pr/actions/runs/42037383251) | dynamic | success |
| [github_actions in /. - Update #1683219459](https://github.com/adewale/good-pr/actions/runs/42037378529) | dynamic | success |
| [install-boundary](https://github.com/adewale/good-pr/actions/runs/42037364893) | push | success |
| [Action pinning](https://github.com/adewale/good-pr/actions/runs/42037364945) | push | success |
| [Ruff](https://github.com/adewale/good-pr/actions/runs/42037365183) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Add shared skill eval harness coverage](https://github.com/adewale/good-pr/pull/2) | `evals/shared-benchmark.json` |
| [#4 Adopt v0.3 eval quality oracles](https://github.com/adewale/good-pr/pull/4) | `evals/oracles/fixture_oracle.py`, `evals/shared-benchmark.json` |
| [#6 Add eval taxonomy fields](https://github.com/adewale/good-pr/pull/6) | `evals/shared-benchmark.json` |
| [#8 Add trace-backed process assertions](https://github.com/adewale/good-pr/pull/8) | `evals/shared-benchmark.json` |
| [#9 Add visual evidence provenance guidance, verified by ablation evals](https://github.com/adewale/good-pr/pull/9) | `evals/shared-benchmark.json` |
| [#11 Teach durable visual evidence and add mechanical PR lint](https://github.com/adewale/good-pr/pull/11) | `evals/shared-benchmark.json` |
| [#14 Point the with-skill arm at the real skill and gate on the pinned harness](https://github.com/adewale/good-pr/pull/14) | `evals/shared-benchmark.json` |
| [#18 Check retired-tool callers and scope PR verification claims](https://github.com/adewale/good-pr/pull/18) | `evals/shared-benchmark.json` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#21 Bump the github-actions group with 3 updates](https://github.com/adewale/good-pr/pull/21) | 2 |
| [#18 Check retired-tool callers and scope PR verification claims](https://github.com/adewale/good-pr/pull/18) | 8 |
| [#17 Avoid duplicate lint runs on pull request branches](https://github.com/adewale/good-pr/pull/17) | 1 |
| [#12 Add Claude-model reproduction of PR #11 visual-evidence eval](https://github.com/adewale/good-pr/pull/12) | 37 |
