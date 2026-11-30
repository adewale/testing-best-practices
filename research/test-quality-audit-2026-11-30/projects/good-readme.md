# adewale/good-readme

All 18 native self-tests passed. In the public CLI-drift benchmark, adding an undeclared -v to the recommended command still earned 5/5 objective checks. Changing only the introduction to “Replace the old command with this one:” reduced the correct answer to 4/5. Both decisions come from the same fixture grader.

Frozen default branch `main` at [`17c42e29537a`](https://github.com/adewale/good-readme/tree/17c42e29537ab9316339b73d57cbc74316cf01bd).

## Reviewed scope

The frozen tree has 30 blobs, two unittest modules, three CI workflows and 23 benchmark cases (21 tune, one holdout, one holdback). The review exercised all native self-tests and sampled one public tune case across its five objective assertions. The independent install-boundary check and model-free manifest checks also ran.

**Package boundary, unittest discovery and model-free manifest validation** — .github/workflows/install-boundary.yml:20 runs the packaging script, discovers tests and invokes Harness 0.6.0 strict validation with ablation checks and blocker audit on pull requests and pushes to main.

Exact-SHA main job install-boundary succeeded on November 5 (run 42037439546, job 127279134661). Local checks passed for the declared skill, 18 tests, 23 manifest cases, five ablations and zero blockers.

**Fixture-backed answer grading** — evals/shared-harness.md:56 documents skill-benchmark benchmark with --allow-scripts. The manifest dispatches the fixture script at evals/shared-benchmark.json:864. CI runs its subprocess self-tests at .github/workflows/install-boundary.yml:22.

The exact-SHA job covers self-tests and manifest validation. A separate local run with pinned Harness 0.6.0 graded five hand-written answers for round3-fixture-cli-drift. Each deferred one qualitative judgment.

**Lint and action pinning** — .github/workflows/ruff.yml:15 selects Ruff 0.16.0 on pull requests and pushes to main. .github/workflows/action-pinning.yml:3 selects pull requests, pushes, merge groups and manual dispatch.

Both exact-SHA jobs succeeded November 5 (lint run 42037432761, job 127279116672, and Check action pins run 42037437164, job 127279128569). Ruff 0.16.0 also passed locally. Action pinning has the hosted receipt only.

## Findings and retained proof

### An undocumented short option earns full credit

Every recommended option must come from the fixture source.

evals/oracles/fixture_oracle.py:156 collects options whose tokens start with two dashes. tests/test_eval_oracles.py:64 covers an invented long option. Adding -v to the canonical command preserved the script’s 4/4 (exit 0) and all 5/5 objective checks. Adding --verbose instead produced 3/4 (exit 1) with uses-source-flags-only naming --verbose and 4/5 overall.

Expected behavior comes from evals/fixtures/round3-cli-drift/src/cli.ts:3 declares compile and lists only --profile. The bin map at evals/fixtures/round3-cli-drift/package.json:1 names widgetc. The manifest asks the author to correct the README from those files at evals/shared-benchmark.json:829.

Repair option recognition in the fixture grader and exercise both forms through its script assertion. Retain the independently sourced fixture and the long-option rejection.

History comparison — related mechanism — Merged PR #10 replaced PR #4’s keyword grader with a fixture-backed command and flag check, including an invented long option. November 26 good-readme-01 covered an accepted stale inline fallback and an equals-form penalty in a sibling manifest assertion. Those controls did not exercise a single-dash option.

Evidence classification — witnessed, missed fault.

[evals/fixtures/round3-cli-drift/package.json L1](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/fixtures/round3-cli-drift/package.json#L1) [evals/fixtures/round3-cli-drift/src/cli.ts L3](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/fixtures/round3-cli-drift/src/cli.ts#L3) [evals/oracles/fixture_oracle.py L156](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/oracles/fixture_oracle.py#L156) [evals/shared-benchmark.json L829](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/shared-benchmark.json#L829) [tests/test_eval_oracles.py L64](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/tests/test_eval_oracles.py#L64)

### An explicit replacement instruction hides the valid command

A fenced command introduced as the replacement is a proposal. A command quoted to show the old README is historical evidence.

evals/oracles/fixture_oracle.py:37 includes both “replace” and “old” as quote cues. At evals/oracles/fixture_oracle.py:98 any matching lead-in skips its entire fence. Changing only “Use this command:” to “Replace the old command with this one:” retained the same source-backed command but reduced the script from 4/4 (exit 0) to 1/4 (exit 1, no proposed command). Only fixture-script-oracle failed in the benchmark, reducing 5/5 to 4/5. The permitted shell-prompt variant retained 5/5.

Expected behavior comes from The task requests a correction at evals/shared-benchmark.json:829. skills/good-readme/SKILL.md:98 permits reporting a retired name as a migration note, and evals/oracles/fixture_oracle.py:11 describes how a quoted prior command differs from a proposal.

Preserve the distinction between an explicit recommendation and a quoted old example. Keep the before/after examples at tests/test_eval_oracles.py:53 and add this paired lead-in control.

History comparison — related mechanism — PR #10 added the quoted-before and nested-proposal controls. November 26 good-readme-01 identified stale inline recommendations. November 29 “A nested quote makes the README grader reject a correct CLI fix” showed lost outer quote context causing a stale quotation to count as a proposal. This flat replacement instruction causes the reverse classification.

Evidence classification — witnessed, rejected allowed change.

[evals/oracles/fixture_oracle.py L11](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/oracles/fixture_oracle.py#L11) [evals/oracles/fixture_oracle.py L37](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/oracles/fixture_oracle.py#L37) [evals/oracles/fixture_oracle.py L98](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/oracles/fixture_oracle.py#L98) [skills/good-readme/SKILL.md L98](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/skills/good-readme/SKILL.md#L98) [evals/shared-benchmark.json L829](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/shared-benchmark.json#L829)

### Install-boundary tests exercise each declaration and distinguish allowed filenames

Each declared skill must be checked for repository-only material while allowing legitimate bundled files.

tests/test_install_boundary.py:83 plants each listed forbidden path and requires its name in the failing process diagnostic. At tests/test_install_boundary.py:90 ordinary near-misses are accepted. At tests/test_install_boundary.py:97 each declaration source is isolated outside fallback discovery, and at tests/test_install_boundary.py:116 only one of two declared roots is dirty. All 12 install-boundary tests passed within the 18-test discovery run.

Expected behavior comes from README.md:19 identifies the installable directory. scripts/check_install_boundary.py:35 resolves declared roots and scripts/check_install_boundary.py:65 defines the scanned paths.

Retain the declaration, path and exit-code checks as independent package-distribution evidence.

History comparison — no finding — The November 23 catalogue records PR #11’s controls being folded into merged PR #10. The November 26 retained-good-tests section identifies this same independent packaging owner.

Evidence classification — retained, positive control.

[scripts/check_install_boundary.py L35](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/scripts/check_install_boundary.py#L35) [scripts/check_install_boundary.py L65](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/scripts/check_install_boundary.py#L65) [tests/test_install_boundary.py L83](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/tests/test_install_boundary.py#L83) [tests/test_install_boundary.py L90](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/tests/test_install_boundary.py#L90) [tests/test_install_boundary.py L97](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/tests/test_install_boundary.py#L97) [tests/test_install_boundary.py L116](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/tests/test_install_boundary.py#L116) [README.md L19](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/README.md#L19)

## Executed checks

**Baseline** — Both exited 0. All 18 self-tests passed and the package scan named skills/good-readme.

```text
From a temporary copy of sources/good-readme, PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v and python3 scripts/check_install_boundary.py
```

**Baseline** — Both exited 0 with Harness 0.6.0. All five ablations validated across a 23-case manifest and the blocker list was empty.

```text
From the same copy, /tmp/test-audit-validation/bin/skill-benchmark validate --strict-leakage --check-ablations evals/shared-benchmark.json and /tmp/test-audit-validation/bin/skill-benchmark audit-manifest --fail-on-blockers evals/shared-benchmark.json
```

**Baseline** — Ruff 0.16.0 exited 0 with “All checks passed!”

```text
From the same copy, /tmp/test-audit-uv-cache/archive-v0/08b-U7f_OCc9IbHe/bin/ruff check .
```

**Baseline** — Harness benchmark exited 0. Canonical correction earned 5/5 objective assertions. The script returned 4/4 and exit 0. The replay driver exited 1 after it compared the five observed script verdicts with the stated expectations and found two mismatches.

```text
From the audit root, python3 evidence/public/good-readme/replay.py sources/good-readme --harness /tmp/test-audit-validation/bin/skill-benchmark (canonical control)
```

**Fault** — 5/5 objective assertions, script 4/4 and exit 0. The undeclared option went unreported.

```text
Same replay.py invocation, unsupported short option control (canonical command plus -v).
```

**Control** — 4/5 objective assertions, script 3/4 and exit 1. uses-source-flags-only named the undeclared flag.

```text
Same replay.py invocation, unsupported long option control (canonical command plus --verbose).
```

**Allowed** — A recommendation introduced with “Replace the old command with this one:” earned 4/5 objective assertions, script 1/4 and exit 1. Adding a shell prompt to the canonical example earned 5/5, script 4/4 and exit 0.

```text
Same replay.py invocation, explicit replacement and shell prompt controls.
```

## Invariant owner and independent checks

The fence reader and command tokenizer own creation of the proposals the grader sees. Carrying quote versus recommendation context into parsing and checking options on each parsed proposal would give the source comparison a single owner. The fixture’s independent package bin map, TypeScript declarations, raw submitted Markdown and public benchmark dispatch remain necessary checks. No change to the installed skill follows from these controls.

## Proposed pull requests

### Create · Calibrate CLI fixture grading for replacement wording and short options

The fixture grader and tests/test_eval_oracles.py own both decisions. Accept the explicit replacement and the shell-prompt example, reject both undocumented option spellings, and retain the existing quoted-old, infrastructure-error and packaging controls. Check the named script assertion through Harness 0.6.0.

Frozen, verified PR #13 (5234578a) edits the skill instructions and benchmark manifest to add separate setup-retirement cases. It does not change the fixture oracle or its self-tests. PR #12 (f548cc83) changes the Ruff workflow trigger, and #16 (e641ac2b) updates action versions in two workflows. The frozen file lists were complete.

## Limits

- All five answers were hand-written controls for one tune case. Each optional judge was deferred. The private holdout and holdback prompts, agents, live skill installs and model effects were outside the sample.
- The CLI fixture supplies source declarations and an install map. No built widget executable is present in its three-file inventory, so the evidence establishes grading behavior against those declarations.

## Tooling observation

Inspect the child script’s own score and diagnostics alongside the enclosing objective row. Here both the rejected correct correction (1/4 internally) and the correctly rejected long option (3/4 internally) appeared as 4/5 to the benchmark reader.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/README.md) | `147f3d2b66593446b922e0e11abfd3d3ae2ffee0` |
| [skills/good-readme/SKILL.md](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/skills/good-readme/SKILL.md) | `ab9f359f2c2cfaff95a575a0e66ec0652656b929` |
| [package.json](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/package.json) | `45f31a5e370160c3eb2943810566d941a92d34b2` |
| [skills.sh.json](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/skills.sh.json) | `21d114355415bc2fb329d54a8f2b1b24e21b8314` |
| [.claude-plugin/marketplace.json](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/.claude-plugin/marketplace.json) | `28f269a19e29458cdb243671edd83abe20959abc` |
| [evals/shared-benchmark.json](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/shared-benchmark.json) | `b76434e46d60d7601dd6732413bd00a6776bd9ee` |
| [evals/shared-harness.md](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/shared-harness.md) | `f73d3dd882c6b169a6fb0821c08c922c7de06987` |
| [evals/ablations/no-ecosystem-conventions.patch](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/ablations/no-ecosystem-conventions.patch) | `ce393b831fff7a4b05fc59b3d2d96e77afcd2d6b` |
| [evals/oracles/fixture_oracle.py](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/oracles/fixture_oracle.py) | `bec3641d308d6a2cc1d95796f71af2d77710ba7b` |
| [evals/fixtures/round3-cli-drift/README.md](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/fixtures/round3-cli-drift/README.md) | `6824795c4c18aabd65128066c449967ff675c077` |
| [evals/fixtures/round3-cli-drift/package.json](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/fixtures/round3-cli-drift/package.json) | `2c4c00d6fa6d476f984415ec20110d89c107258a` |
| [evals/fixtures/round3-cli-drift/src/cli.ts](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/evals/fixtures/round3-cli-drift/src/cli.ts) | `161a0dd4a0b898f7fe963b5194b4c52e68b3f56a` |
| [tests/test_eval_oracles.py](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/tests/test_eval_oracles.py) | `7195899786e04cc728d5187a067c31971ec1cc45` |
| [scripts/check_install_boundary.py](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/scripts/check_install_boundary.py) | `901e676db0b45e53355a664b6e50999ab6309ee2` |
| [tests/test_install_boundary.py](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/tests/test_install_boundary.py) | `84c95bac288006eea462229d346557f5235c05b8` |
| [.github/workflows/install-boundary.yml](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/.github/workflows/install-boundary.yml) | `7e63640f9a6282e1cb8df8044be23876a6723cfe` |
| [.github/workflows/ruff.yml](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/.github/workflows/ruff.yml) | `0528404cdd082c0e8608d6c761e52b51e941cd64` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [ruff.toml](https://github.com/adewale/good-readme/blob/17c42e29537ab9316339b73d57cbc74316cf01bd/ruff.toml) | `3ab0cc7593b3abf4523dc7004e30b1be11fc6f05` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [controls.json](../evidence/good-readme/controls.json) | `a7e389a9e88dad41a13d2c7f6f795278aeeeee237368737bb1118d7c71a3895b` |
| [native-baseline.txt](../evidence/good-readme/native-baseline.txt) | `d3f7ff75b7b96c5fa7ce4846ba0883ec1788243f002d0860d296c28e23ed85a6` |
| [replay.py](../evidence/good-readme/replay.py) | `dca7fc50fb0574695377b572f18eee100c29425a89c6a3c83eb9b83a3463611c` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1733596879](https://github.com/adewale/good-readme/actions/runs/45913624727) | dynamic | success |
| [github_actions in /. - Update #1733596809](https://github.com/adewale/good-readme/actions/runs/45913622521) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1717537670](https://github.com/adewale/good-readme/actions/runs/44641493303) | dynamic | success |
| [github_actions in /. - Update #1717537556](https://github.com/adewale/good-readme/actions/runs/44641488001) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1699652381](https://github.com/adewale/good-readme/actions/runs/43332708567) | dynamic | success |
| [github_actions in /. - Update #1699652253](https://github.com/adewale/good-readme/actions/runs/43332706238) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1684197150](https://github.com/adewale/good-readme/actions/runs/42132918016) | dynamic | success |
| [github_actions in /. - Update #1684197076](https://github.com/adewale/good-readme/actions/runs/42132913411) | dynamic | success |
| [github_actions in /. - Update #1683219989](https://github.com/adewale/good-readme/actions/runs/42037447087) | dynamic | success |
| [github_actions in /. - Update #1683219967](https://github.com/adewale/good-readme/actions/runs/42037443226) | dynamic | success |
| [install-boundary](https://github.com/adewale/good-readme/actions/runs/42037439546) | push | success |
| [Action pinning](https://github.com/adewale/good-readme/actions/runs/42037437164) | push | success |
| [Ruff](https://github.com/adewale/good-readme/actions/runs/42037432761) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#4 Adopt v0.3 eval quality oracles](https://github.com/adewale/good-readme/pull/4) | `evals/oracles/fixture_oracle.py` |
| [#10 Make eval oracles check real commands, scope README checks, and self-test the install-boundary gate](https://github.com/adewale/good-readme/pull/10) | `evals/oracles/fixture_oracle.py`, `tests/test_eval_oracles.py`, `tests/test_install_boundary.py` |
| [#11 Test audit: self-tests for the install-boundary gate](https://github.com/adewale/good-readme/pull/11) | `tests/test_install_boundary.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#16 Bump the github-actions group with 3 updates](https://github.com/adewale/good-readme/pull/16) | 2 |
| [#13 Retire obsolete setup instructions after tooling changes](https://github.com/adewale/good-readme/pull/13) | 2 |
| [#12 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/good-readme/pull/12) | 1 |
