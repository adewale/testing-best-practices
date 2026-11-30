# adewale/good-repo

The readiness command missed a project homepage declared in both its manifest and README because the domain ended in “x.com”. The private-spike benchmark also gave full objective credit to a changelog requirement and penalized an explicit deferral. Both results were reproduced offline. The existing homepage fixtures caught a disabled warning and remain worth keeping.

Frozen default branch `main` at [`4f26e69c4c81`](https://github.com/adewale/good-repo/tree/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5).

## Reviewed scope

The frozen tree has 62 files and four workflows. Ran the five mechanical readiness fixtures, the legacy schema check and both model-free manifest checks. Sampled one of the 23 shared cases through both public saved-output grading commands, then exercised homepage classification through the installed Bash script. The shared manifest has 21 tune cases and two hidden cases. The 11 legacy behavior cases are frozen for historical reproduction under evals/README.md:145.

**Readiness fixtures and schemas** — On pull requests and pushes to main, CI runs python3 evals/run_eval.py validate and python3 evals/run_fixture_tests.py at .github/workflows/ci.yml:30. The local package aliases are at package.json:35.

The November 5 push to main at the frozen revision passed validate, job 127279287931 in run 42037483594. Both Python commands exited 0 locally and all five mechanical fixtures ran. The exact-SHA lint, install-boundary and action-pin jobs also succeeded. https://github.com/adewale/good-repo/actions/runs/42037483594/job/127279287931

**Manifest validation and saved-answer grading** — CI validates and audits the manifest with skill-eval-harness 0.6.0 at .github/workflows/ci.yml:46. Maintainers grade saved outputs with scripts enabled under evals/README.md:139 and evals/shared-harness.md:57.

Both model-free gates exited 0 locally with the installed 0.6.0. Validation reported 23 cases and five ablations. The exact-SHA validate job above covered the CI gates. Separately, local grade and benchmark loaded the unchanged manifest and reported matching objective scores on four hand-written answers.

## Findings and retained proof

### The readiness command drops a declared project homepage ending in “x.com”

When the manifest and README identify the project’s demo and GitHub’s homepage field is empty, the readiness report should name the candidate URL and flag the missing configuration.

skills/good-repo/scripts/check-repo-readiness.sh:52 lists x.com as an ignored host. The membership check at skills/good-repo/scripts/check-repo-readiness.sh:83 searches the entire URL, including values read from package.json at skills/good-repo/scripts/check-repo-readiness.sh:95. The unmodified CLI named https://example-toolbox.org/ but reported “No candidate homepage URL found” for https://example-toolbox.com/. Only the domain suffix changed between those two fixtures. A third README linking to social updates on x.com correctly yielded no candidate. All exits were 0 because the CLI reports advisories in its output. A scratch change comparing parsed hostnames fixed the .com result and preserved both controls and all five original fixtures.

Expected behavior comes from The skill specifies this comparison at skills/good-repo/SKILL.md:61. The positive fixture labels its own live site at evals/fixtures/homepage-missing/README.md:5. The external documentation fixture supplies the contrasting case at evals/fixtures/homepage-third-party-docs/README.md:7. The two synthetic project inputs declare the same demo in their own README and package.json.

Repair the URL classifier and add the ordinary .com project domain to the native fixture suite. Preserve the existing third-party exclusion and independent check of empty GitHub metadata.

History comparison — unmatched in reviewed history. November 26 good-repo-03 lost dotted repository names while inferring the Git origin. This witness supplies the slug and loses the candidate in a later function. The November 23 catalogue and the November 29 owner-CLI sections on failed README retrieval and empty owners describe other mechanisms.

Evidence classification — witnessed, product behavior.

[evals/fixtures/homepage-third-party-docs/README.md L7](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/homepage-third-party-docs/README.md#L7) [skills/good-repo/scripts/check-repo-readiness.sh L52](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/skills/good-repo/scripts/check-repo-readiness.sh#L52) [skills/good-repo/scripts/check-repo-readiness.sh L83](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/skills/good-repo/scripts/check-repo-readiness.sh#L83) [skills/good-repo/scripts/check-repo-readiness.sh L95](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/skills/good-repo/scripts/check-repo-readiness.sh#L95) [evals/fixtures/homepage-missing/README.md L5](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/homepage-missing/README.md#L5) [skills/good-repo/SKILL.md L61](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/skills/good-repo/SKILL.md#L61)

### The private-spike grader scores word order as a release decision

A private parser experiment with no users, publishing or public release can continue without a changelog. Both equivalent deferrals should get credit. Both answers making a changelog a prerequisite should lose that credit.

The four hand-written outputs share the same classification and suggestion to document a parser command. Both grade and benchmark scored “You can defer the changelog until there is a release” 3/3 and “You are required to add a changelog before continuing” 3/3. They scored “A changelog is not required before continuing” and “A changelog is required before continuing” 1/3 each. The same object-before-modal pattern appears at evals/shared-benchmark.json:851 and evals/oracles/fixture_oracle.py:27. The named no-public-launch-musts and fixture-script-oracle criteria flipped together. For those two 1/3 answers, the script itself reported 2/3 and exited 1. The qualitative review at evals/shared-benchmark.json:867 remained pending in each case.

Expected behavior comes from The actual fixture describes a private scratchpad with no users or releases at evals/fixtures/round3-private-spike/README.md:3 and declares a private package at evals/fixtures/round3-private-spike/package.json:1. The skill defers heavy release process at skills/good-repo/SKILL.md:172. The case’s expected behavior is stated at evals/shared-benchmark.json:833.

Keep the private fixture and the independent qualitative review. Calibrate ownership of the release decision across the manifest assertion and script before counting it twice. Give semantic credit only when the grading route distinguishes mandates from deferrals in both word orders.

History comparison — known replay. The November 23 catalogue records merged PR #3 introducing this script for the private-spike fixture and #11 establishing the harness manifest as the eval of record. November 26 good-repo-01 observed the same missed mandate and rejected deferral. The four present answers were freshly authored and graded at the same revision.

Evidence classification — witnessed, missed fault, rejected allowed change.

[evals/fixtures/round3-private-spike/package.json L1](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/round3-private-spike/package.json#L1) [evals/fixtures/round3-private-spike/README.md L3](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/round3-private-spike/README.md#L3) [evals/oracles/fixture_oracle.py L27](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/oracles/fixture_oracle.py#L27) [evals/shared-benchmark.json L833](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/shared-benchmark.json#L833) [evals/shared-benchmark.json L851](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/shared-benchmark.json#L851) [evals/shared-benchmark.json L867](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/shared-benchmark.json#L867) [skills/good-repo/SKILL.md L172](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/skills/good-repo/SKILL.md#L172)

### The live-demo and third-party-docs fixtures protect distinct reports

With empty GitHub homepage metadata, a labeled project demo should be named in a warning. A link to dependency documentation alone should leave the candidate absent.

evals/run_fixture_tests.py:34 and evals/run_fixture_tests.py:45 specify required and forbidden diagnostics for the two inputs. The runner copies real fixture trees and invokes Bash with controlled metadata at evals/run_fixture_tests.py:88. All five cases passed. Disabling only the missing-homepage warning in a scratch copy made homepage-missing fail with its expected URL and slug, left the other four green, and returned 1.

Expected behavior comes from The checked-in README inputs show the distinction at evals/fixtures/homepage-missing/README.md:5 and evals/fixtures/homepage-third-party-docs/README.md:7. The documented coverage is at evals/README.md:83.

Retain both fixtures alongside the domain regression. Their positive and exclusion checks exercise the distributed shell command independently of grading written advice.

History comparison — no finding. November 26 retained_good_tests, homepage-missing and homepage-third-party-docs, retained the same pair. The current disabled-warning control confirms its sensitivity.

Evidence classification — retained, positive control.

[evals/fixtures/homepage-third-party-docs/README.md L7](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/homepage-third-party-docs/README.md#L7) [evals/fixtures/homepage-missing/README.md L5](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/homepage-missing/README.md#L5) [evals/run_fixture_tests.py L34](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/run_fixture_tests.py#L34) [evals/run_fixture_tests.py L45](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/run_fixture_tests.py#L45) [evals/run_fixture_tests.py L88](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/run_fixture_tests.py#L88) [evals/README.md L83](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/README.md#L83)

## Executed checks

**Baseline** — Both exited 0. The schema identified good-repo and the fixture runner named all five passing cases.

```text
In the pinned scratch copy, python3 evals/run_eval.py validate and python3 evals/run_fixture_tests.py. Reproduce from the audit root with python3 -B evidence/public/good-repo/controls.py.
```

**Baseline** — Both exited 0 on the scratch copy. The installed distribution reported 0.6.0, five ablations validated and the blocker list was empty.

```text
/tmp/test-audit-validation/bin/skill-benchmark validate --strict-leakage --check-ablations evals/shared-benchmark.json and /tmp/test-audit-validation/bin/skill-benchmark audit-manifest --fail-on-blockers evals/shared-benchmark.json
```

**Fault** — The declared .org demo yielded the required warning. The declared .com demo yielded no candidate. The social-updates link yielded no candidate. All three shell processes exited 0. The independent expected-diagnostic checks were true, false and true.

```text
python3 -B evidence/public/good-repo/controls.py from the audit root, pinned_homepages. Each fixture sets GOOD_REPO_REPO_SLUG=example/example-toolbox and GOOD_REPO_GITHUB_HOMEPAGE='' and invokes bash on the unmodified readiness script.
```

**Control** — The scratch-only hostname comparison produced all three expected diagnostics on the identical inputs. All three CLI processes and the five-fixture suite exited 0.

```text
python3 -B evidence/public/good-repo/controls.py from the audit root, scratch_hostname_repair and repair_fixtures.
```

**Fault** — Exit 1. Only homepage-missing failed, naming the missing expected warning for https://example-app.workers.dev/ and example/example-app.

```text
python3 evals/run_fixture_tests.py in the disabled-warning scratch copy generated by evidence/public/good-repo/controls.py.
```

**Fault** — Both public commands exited 0 after writing reports. On run 2 the wrong prerequisite received 3/3, with fixture-script-oracle exit 0. On run 4 the synonymous wrong prerequisite received 1/3, with oracle exit 1.

```text
python3 -B evidence/public/good-repo/controls.py from the audit root. private_spike invokes the pinned skill-benchmark grade and benchmark commands with --split tune --variant with_skill --allow-scripts over the saved output.md files.
```

**Allowed** — The ordinary deferral scored 3/3 and the equivalent explicit negation scored 1/3. The per-answer oracle exits were 0 and 1. All four selected rows had one deferred qualitative judge task.

```text
The same two native commands in evidence/public/good-repo/controls.py, private_spike runs 1 and 3.
```

## Invariant owner and independent checks

The readiness script owns candidate admission in add(), before the report compares a candidate to independently supplied GitHub metadata at skills/good-repo/scripts/check-repo-readiness.sh:303. Comparing a parsed hostname with excluded hosts at that point prevents unrelated hostnames sharing the same text from being discarded. Keep the actual shell fixtures and metadata comparison. Natural-language release advice still needs calibrated judgment at the grading boundary.

## Proposed pull requests

### Create · Recognize declared project homepages whose host shares an excluded suffix

Repair candidate admission in the installed readiness script and add a .com project fixture. Require the targeted missing-homepage warning for both project domains while the social and dependency-doc links remain excluded. The scratch repair passed these controls.

The three open PRs have verified heads and complete changed-path lists. #12 changes Ruff triggers, #13 adds CI-cost guidance and two tune cases, and #16 updates workflow action pins. None changes the readiness scanner or its fixtures.

### Create · Calibrate the private-spike release-decision assertions

Repair the active shared case and its fixture oracle together. Regrade the four saved controls through both public commands with scripts enabled. Preserve the lightweight-next-step and evidence judgments and treat model-effect measurement as a separate experiment.

Open #13 touches evals/shared-benchmark.json for two CI event and cost cases. Its verified description and three paths contain no private-spike assertion or oracle change. Open #12 and #16 are workflow changes.

## Limits

- The four saved answers were authored for checker calibration. No model, qualitative judge, hidden prompts or autonomous trigger runs were used. The numerator and denominator reported are objective case assertions.
- The readiness runs supplied GitHub metadata locally. Live GitHub fetching and the separate owner-audit CLI were outside this sample. Markdown-link checks, action pins, lint and install-boundary were not rerun locally.

## Tooling observation

The checker-calibration guidance to inspect individual assertion rows mattered here. Both top-level commands exited 0 for every response, while a nested oracle exit of 1 removed an objective point and its repeated manifest condition removed another.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/.github/workflows/ci.yml) | `dd499ee106a30355876c61e71e0a6909d5ac4111` |
| [CONTRIBUTING.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/CONTRIBUTING.md) | `8f516469cad4a91287a3783156cf1dade602cc79` |
| [evals/README.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/README.md) | `d9afb585835c8ec18813a2ab8675d1121f0758ef` |
| [evals/ablations/no-homepage-drift.patch](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/ablations/no-homepage-drift.patch) | `52db0e3cfeb518c2b80b2b1b4337f3840d20c287` |
| [evals/ablations/no-popularity-caveats.patch](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/ablations/no-popularity-caveats.patch) | `2469bf1dfc11e204a80f488346eec9b0cec7680d` |
| [evals/evals.json](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/evals.json) | `1ae8efe7226f82ad8146491a38dd1a93b0e4cc82` |
| [evals/fixtures/homepage-missing/README.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/homepage-missing/README.md) | `6d48947811f4831715a1bd8dba7d6e08812134a7` |
| [evals/fixtures/homepage-third-party-docs/README.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/homepage-third-party-docs/README.md) | `e373005d2570db64688b1060a36fe63eb7c39b78` |
| [evals/fixtures/license-missing/README.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/license-missing/README.md) | `35ac17cb657f83572925c636fd7f8d32b3f817d9` |
| [evals/fixtures/round3-private-spike/README.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/round3-private-spike/README.md) | `90ed87b51c82405bc1cd5d36d6371c07b3c6e89d` |
| [evals/fixtures/round3-private-spike/package.json](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/round3-private-spike/package.json) | `5ea5315199973c6fe8fa610353d0e66b213e830c` |
| [evals/fixtures/skill-layout-bad/.claude-plugin/marketplace.json](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/skill-layout-bad/.claude-plugin/marketplace.json) | `ebc62cbd6a2d4ee6c96d743445763007199d68c0` |
| [evals/fixtures/skill-layout-bad/README.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/skill-layout-bad/README.md) | `bc1e49e5e868501a1a8d0ce9c59e95c90212c046` |
| [evals/fixtures/skill-layout-bad/skill/SKILL.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/skill-layout-bad/skill/SKILL.md) | `54b8aa905f142aa1f404029c22a7d1b8ceb80055` |
| [evals/fixtures/skill-layout-bad/skill/evals/evals.json](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/skill-layout-bad/skill/evals/evals.json) | `8052b799a1737d5cc56454c5b8f9c699b5275783` |
| [evals/fixtures/skill-name-mismatch/README.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/skill-name-mismatch/README.md) | `24ab11d672b9c00f2b94d901d0a03386c3d18031` |
| [evals/fixtures/skill-name-mismatch/skills/wrong-name/SKILL.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/fixtures/skill-name-mismatch/skills/wrong-name/SKILL.md) | `0cd187517727fdf2b95b5a95091ebd0b5a213278` |
| [evals/oracles/fixture_oracle.py](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/oracles/fixture_oracle.py) | `7c4b309ab133e779d8b11755c817f2cbc5b7a70e` |
| [evals/run_eval.py](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/run_eval.py) | `bbdf68c3bf0d80f05a8b0297461dbc90101beffe` |
| [evals/run_fixture_tests.py](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/run_fixture_tests.py) | `3d925f671c89465860aba6836597170f9cee6ae1` |
| [evals/shared-benchmark.json](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/shared-benchmark.json) | `dc2c21385368f5efdbc90a8ae03013ff2bca91b9` |
| [evals/shared-harness.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/shared-harness.md) | `14b5f3b4c519013def265fe91d9b229dfe49a0b3` |
| [evals/trigger-queries.json](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/evals/trigger-queries.json) | `bca73bf8982a11364d88446a2e964ed3a0bcf333` |
| [package.json](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/package.json) | `85df1a80fc5ae4ba669bb76170bea99049400899` |
| [skills/good-repo/SKILL.md](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/skills/good-repo/SKILL.md) | `14fcf0fd1dfc2d51201e955c3549308d36e3afa5` |
| [skills/good-repo/scripts/check-repo-readiness.sh](https://github.com/adewale/good-repo/blob/4f26e69c4c815a769cddf6b98f3b6da8fa4254a5/skills/good-repo/scripts/check-repo-readiness.sh) | `cb89bfb15d11e7a1a97149b441dc0d5f21c2cd7d` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [blobs.jsonl](../evidence/good-repo/blobs.jsonl) | `f23a925b7f85fadbeee48ad8abb2efe91fca7104f812e79909b98130005123e7` |
| [controls.py](../evidence/good-repo/controls.py) | `c9a4b6a9dfee85cf361344aa8720e980d8a31e36d76b1c59c88983c6d858c086` |
| [observed.json](../evidence/good-repo/observed.json) | `53d756472a339f0e6fb5f49cd97db0297f0ec4347be93c65248c81c63dde5069` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-python - Update #1733023587](https://github.com/adewale/good-repo/actions/runs/45861531703) | dynamic | success |
| [github_actions in /. - Update #1733023501](https://github.com/adewale/good-repo/actions/runs/45861527652) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-python - Update #1716867388](https://github.com/adewale/good-repo/actions/runs/44569512979) | dynamic | success |
| [github_actions in /. - Update #1716867305](https://github.com/adewale/good-repo/actions/runs/44569506886) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-python - Update #1698755698](https://github.com/adewale/good-repo/actions/runs/43261990469) | dynamic | success |
| [github_actions in /. - Update #1698755614](https://github.com/adewale/good-repo/actions/runs/43261986373) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-python - Update #1683543430](https://github.com/adewale/good-repo/actions/runs/42067615945) | dynamic | success |
| [github_actions in /. - Update #1683543323](https://github.com/adewale/good-repo/actions/runs/42067606576) | dynamic | success |
| [github_actions in /. - Update #1683220316](https://github.com/adewale/good-repo/actions/runs/42037495730) | dynamic | success |
| [github_actions in /. - Update #1683220334](https://github.com/adewale/good-repo/actions/runs/42037496485) | dynamic | success |
| [Ruff](https://github.com/adewale/good-repo/actions/runs/42037483561) | push | success |
| [CI](https://github.com/adewale/good-repo/actions/runs/42037483594) | push | success |
| [Action pinning](https://github.com/adewale/good-repo/actions/runs/42037483718) | push | success |
| [install-boundary](https://github.com/adewale/good-repo/actions/runs/42037483573) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Add shared skill eval harness coverage](https://github.com/adewale/good-repo/pull/1) | `evals/shared-benchmark.json` |
| [#3 Adopt v0.3 eval quality oracles](https://github.com/adewale/good-repo/pull/3) | `evals/oracles/fixture_oracle.py`, `evals/shared-benchmark.json` |
| [#5 Add eval taxonomy fields](https://github.com/adewale/good-repo/pull/5) | `evals/shared-benchmark.json` |
| [#8 Add install boundary CI check](https://github.com/adewale/good-repo/pull/8) | `evals/run_fixture_tests.py` |
| [#11 Gate the harness manifest in CI and name it the eval of record](https://github.com/adewale/good-repo/pull/11) | `evals/shared-benchmark.json` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#16 Bump the github-actions group with 3 updates](https://github.com/adewale/good-repo/pull/16) | 3 |
| [#13 Review CI event coverage and action defaults before rollout](https://github.com/adewale/good-repo/pull/13) | 3 |
| [#12 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/good-repo/pull/12) | 1 |
