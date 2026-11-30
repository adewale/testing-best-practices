# adewale/MaintainerBot

The rejection command's own usage example saves the literal fingerprint `--` and leaves the intended recommendation eligible. The working invocation saves the intended rejection and suppresses the recommendation, but then one of five focused Vitest tests fails because it expects the working ledger to be empty. One repair can cover the command and permit normal ledger updates.

Frozen default branch `main` at [`8d6b87a72133`](https://github.com/adewale/MaintainerBot/tree/8d6b87a7213391c2de68181b33edc3aeda5e6aa3).

## Reviewed scope

The frozen main tree has 60 files, including nine Vitest files and three workflows. Selected the path from the maintainer's local reject command through the JSON ledger to the deterministic recommendation list. Ran the entire five-case rejection test file and used repository facts from the pipeline golden as input to the real report builder. Inspected the no-model golden's hand-written ledger and selection. The other eight Vitest files and remote execution tiers were outside this run.

**Maintainer rejection command and deterministic reader** — package.json:22 selects node scripts/reject.mjs. Ran both pnpm 9.12.3 argument forms and passed the resulting file into rejectedFingerprints and buildDeterministicReport.

Local Node 24.22.3, an independent copy of the lockfile-matching dependency tree, temporary ledger and offline repository facts. The targeted CI tests read fixtures. The saved CI receipt does not identify a command-line ledger exercise.

**Rejection unit tests and pipeline golden** — On a pull request or main push, .github/workflows/ci.yml:25 runs pnpm test, mapped to vitest run at package.json:18. Local selection was vitest run tests/rejections.test.ts with the repository's test-mode Vite configuration.

Pinned CI check job 127277980216 in run 42037104007 succeeded on November 5. On the unmodified snapshot all five local rejection tests passed. The latest captured main workflow, the daily scheduled invoke in run 46289827144, failed on November 29 at the same SHA. It is an operational job and supplies no Vitest result.

## Findings and retained proof

### The advertised reject command records the separator as the fingerprint

A maintainer following the CLI usage should persist the supplied fingerprint, reason and repository. The deterministic report should then suppress that fingerprint.

With the pristine ledger, the printed pnpm command exited 0 and stored [`--`, the target fingerprint, `Tracked elsewhere`] as [fingerprint, reason, repo]. scripts/reject.mjs:3 consumes pnpm's forwarded separator as the first value. src/maintenance/daily.ts:615 read only `--`; the target remained in recommendations after filtering at src/maintenance/daily.ts:1526. The same arguments without the separator saved all three fields correctly and removed the target. The unaltered five-test file passed on the clean checkout. tests/rejections.test.ts:42 and tests/daily-pipeline.golden.test.ts:210 construct their own ledger rows.

Expected behavior comes from scripts/reject.mjs:5 prints the argument order and separator. package.json:5 pins pnpm 9.12.3. AGENTS.md:6 promises suppression of rejected work. The named missing-CI action is independently specified at tests/rejections.test.ts:38, and tests/fixtures/golden-run-context.json:48 supplies a repository without CI.

Accept the documented separator and preserve the working bare-argument form. Test the package command against a temporary ledger, inspect the stored fields, and pass the bytes to the production reader. The diagnostic parser change suppressed the intended recommendation and a repeated rejection left one row.

History comparison — unmatched in reviewed history. Merged PR #2 replaced an imitation filter with tests of the real reader and report builder. November 26 MaintainerBot-03 started with a correct ledger row and found that rendered Markdown repeated an action. This failure happens when the maintainer writes the row. The November 29 failed-scan and historical-reference findings concern different owners.

Evidence classification — witnessed, product behavior, missed fault.

[tests/fixtures/golden-run-context.json L48](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/fixtures/golden-run-context.json#L48) [tests/daily-pipeline.golden.test.ts L210](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/daily-pipeline.golden.test.ts#L210) [src/maintenance/daily.ts L615](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/src/maintenance/daily.ts#L615) [src/maintenance/daily.ts L1526](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/src/maintenance/daily.ts#L1526) [tests/rejections.test.ts L38](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/rejections.test.ts#L38) [tests/rejections.test.ts L42](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/rejections.test.ts#L42) [scripts/reject.mjs L5](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/scripts/reject.mjs#L5) [scripts/reject.mjs L3](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/scripts/reject.mjs#L3) [package.json L5](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/package.json#L5) [AGENTS.md L6](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/AGENTS.md#L6)

### The example-ledger test fails after a valid maintainer update

A ledger can contain documentation examples and active rejections together. Only active fingerprints should suppress recommendations.

After the working command recorded one genuine decision in a scratch copy, the original Vitest file exited 1 with four passes. Only tests/rejections.test.ts:60 failed, expecting an empty Set and receiving the intended missing-CI fingerprint. Both the committed examples and the product's suppression behavior remained intact. A diagnostic test with distinct active and example rows passed all five cases on that updated ledger. With the reader changed to select examples, both the original and diagnostic suites failed the two intended reader assertions.

Expected behavior comes from The tracked data/rejections.json:3 has distinct rejected and examples arrays. scripts/reject.mjs:13 adds active rows to that same file. docs/OPERATIONS.md:97 identifies it as the file a maintainer uploads. The existing assertion at tests/rejections.test.ts:49 supplies the independent expected active fingerprints.

Keep the example-presence check and use a mixed fixture to assert the exact active set. Retain the independent malformed-input and surviving recommendation/draft tests at tests/rejections.test.ts:63 and tests/rejections.test.ts:94.

History comparison — related mechanism. Merged PR #2 introduced this exact committed-ledger assertion as proof that examples are inert. Its reviewed cases used the empty seed. November 26 MaintainerBot-03 addressed human-facing output after a correct rejection. The new witness exercises the same file after an operator's allowed update.

Evidence classification — witnessed, rejected allowed change.

[tests/rejections.test.ts L49](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/rejections.test.ts#L49) [tests/rejections.test.ts L60](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/rejections.test.ts#L60) [data/rejections.json L3](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/data/rejections.json#L3) [docs/OPERATIONS.md L97](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/docs/OPERATIONS.md#L97) [scripts/reject.mjs L13](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/scripts/reject.mjs#L13)

## Executed checks

**Baseline** — Vitest 4.1.11 passed all five tests, exit 0. pnpm run reject with no arguments exited 1, left the ledger empty and printed the separator-bearing usage.

```text
From the audit root: python3 evidence/public/MaintainerBot/ledger-probe.py --installed /tmp/maintainerbot-current-audit-c5exkb2l/source --pnpm /tmp/maintainerbot-current-audit-c5exkb2l/runner/node_modules/pnpm/bin/pnpm.cjs. In a private scratch copy it runs node node_modules/vitest/vitest.mjs run tests/rejections.test.ts.
```

**Fault** — Command exit 0 and reported 'Recorded rejection: --'. The intended CI recommendation was present with the empty ledger and still present after the command.

```text
The probe runs pnpm run reject -- adewale/bravo:missing-ci:add-basic-ci-checks 'Tracked elsewhere' adewale/bravo against the pristine file, then invokes the real parser and deterministic report builder.
```

**Allowed** — CLI exit 0, the reason and repository matched and the real reader suppressed the action. Vitest exited 1 with the single empty-set assertion failing.

```text
Reset the seed, run pnpm run reject adewale/bravo:missing-ci:add-basic-ci-checks 'Tracked elsewhere' adewale/bravo, then run the same parser, report and five Vitest cases.
```

**Control** — Both invocations exited 0 and together produced one active record. The report suppressed the target and Vitest accepted the populated ledger, five passed, exit 0.

```text
In the scratch writer, consume a leading separator before assigning positions. Run both pnpm forms for the same fingerprint. Replace the empty-set oracle with explicit active and example rows; rerun the five native cases.
```

**Fault** — Both runs exited 1 with two intended failures and three passes. The reader lost the specified active rows and promoted documentation examples. This preserves the original test's sensitivity to that error.

```text
In separate probe phases, change the reader from .rejected to .examples and run the same Vitest file against the original and mixed-fixture assertions.
```

## Invariant owner and independent checks

The CLI is the creation authority for locally recorded decisions. Consume the optional separator once before constructing a row, then use that same row for identity and persistence. Keep parsing of externally stored JSON at src/maintenance/daily.ts:612 and the report's actual fingerprint filter at src/maintenance/daily.ts:1526. Each protects a different boundary.

## Proposed pull requests

### Create · Honor the rejection CLI usage and test a populated ledger

One owner covers both observed failures. Run both advertised and existing invocation forms with one fingerprint against a temporary copy of the ledger, verify exact fields and idempotence, and exercise the real reader. Accept a valid populated file while continuing to fail when example rows become active.

All four frozen PR heads and complete path lists were verified. #7 changes only the obsolete README pre-push test command. #8 changes analyst guidance and prompt-cache reuse. #10 updates CI actions and #1 is a Flue runtime migration. None changes scripts/reject.mjs or tests/rejections.test.ts.

## Limits

- The witness covers the local ledger and structured deterministic recommendations. It does not measure deployed R2 contents, rendered Markdown or a live model's recommendations.
- The pipeline golden was inspected and its repository facts supplied to the pure report builder. The full pipeline, worker bindings, full Vitest suite and Cloudflare build were not run locally.

## Tooling observation

The old and diagnostic tests both rejected the same reader error. Exercising the package manager's argument forwarding and then rerunning the tests on its real output distinguished a broken public command from an overstrict assertion on valid data.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [AGENTS.md](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/AGENTS.md) | `403862b6d6943fd6236884a85db847a1060dc311` |
| [README.md](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/README.md) | `731a5559e20a5c00fc92a82253de553d35426648` |
| [SPEC.md](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/SPEC.md) | `2026b0b22b1a97f4a0d7eab75f211aad50d5fb16` |
| [.gitignore](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/.gitignore) | `5122c21ac1f1a934dd848abb824196d7eabca1bf` |
| [.github/workflows/ci.yml](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/.github/workflows/ci.yml) | `84caeb41053ff7edf802b0456a478e0f20f75937` |
| [.github/workflows/daily-maintenance.yml](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/.github/workflows/daily-maintenance.yml) | `2eb1fe13dd95479153ce86da8ab0db3767040f2f` |
| [docs/OPERATIONS.md](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/docs/OPERATIONS.md) | `50dd1921a1f4cfc49f4c9a7bab8014617ce8615c` |
| [package.json](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/package.json) | `444acae705803155fae6b2fd064ef5eb3e870e7e` |
| [pnpm-lock.yaml](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/pnpm-lock.yaml) | `74f4780f0af0593d17bec4f1fb42a037b6c9ccee` |
| [vite.config.ts](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/vite.config.ts) | `110d21f54004176cf3ad8714a3f640deacde85d0` |
| [scripts/reject.mjs](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/scripts/reject.mjs) | `11f5d9870bb5373c3930ef1ee8b9e375e5ba02bb` |
| [data/rejections.json](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/data/rejections.json) | `dae1f76c0aecabd22a3be75467c6fda4c1f80d99` |
| [src/maintenance/daily.ts](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/src/maintenance/daily.ts) | `24f6b2ca17d258fd625a5c6d8776ef89d19b9b61` |
| [src/maintenance/schemas.ts](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/src/maintenance/schemas.ts) | `aa712ce0e6983027432274a5d6a5c0db6c24ee84` |
| [src/agents/report-analyst.ts](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/src/agents/report-analyst.ts) | `9833e481a7290c766d23ab7fb03ccacfcb5b3b26` |
| [src/providers.ts](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/src/providers.ts) | `2d3ab266344165561aff9aff57f31e371754843f` |
| [tests/rejections.test.ts](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/rejections.test.ts) | `4452c62dea83fbc5299e66014dc0c6112841bb11` |
| [tests/daily-pipeline.golden.test.ts](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/daily-pipeline.golden.test.ts) | `ad97b51fba4aa9e711c8382b54bc5aa76ac27fb2` |
| [tests/fixtures/golden-run-context.json](https://github.com/adewale/MaintainerBot/blob/8d6b87a7213391c2de68181b33edc3aeda5e6aa3/tests/fixtures/golden-run-context.json) | `001498e76eb320d2071a64e78dec0b0dfbce194f` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [ledger-probe.py](../evidence/MaintainerBot/ledger-probe.py) | `f7e9ff3a01e8b756dc41306c1f543e01eae16d7f17665765d2aef62c8f4216e9` |
| [ledger-probe.txt](../evidence/MaintainerBot/ledger-probe.txt) | `dd56a8f5d552d3da7ef722a2b4db2293377f5be39c8153353f3dddced0abea25` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/46289827144) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/46170347468) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/46051712840) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/45879347847) | schedule | failure |
| [github_actions in / for actions/checkout, pnpm/action-setup, actions/setup-node, gitleaks/gitleaks-action - Update #1731780467](https://github.com/adewale/MaintainerBot/actions/runs/45756069585) | dynamic | success |
| [github_actions in /. - Update #1731780398](https://github.com/adewale/MaintainerBot/actions/runs/45756066489) | dynamic | success |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/45680878046) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/45476212771) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/45264781736) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/45046669813) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/44925752579) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/44785132606) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/44583617660) | schedule | failure |
| [github_actions in / for actions/checkout, pnpm/action-setup, actions/setup-node, gitleaks/gitleaks-action - Update #1715764091](https://github.com/adewale/MaintainerBot/actions/runs/44459250360) | dynamic | success |
| [github_actions in /. - Update #1715763963](https://github.com/adewale/MaintainerBot/actions/runs/44459246941) | dynamic | success |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/44363453364) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/44146152877) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/43938822433) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/43733792518) | schedule | failure |
| [Daily MaintainerBot Run](https://github.com/adewale/MaintainerBot/actions/runs/43611280794) | schedule | failure |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Test the real rejection filter and deterministic no-model handoff](https://github.com/adewale/MaintainerBot/pull/2) | `src/maintenance/daily.ts`, `tests/rejections.test.ts`, `tests/daily-pipeline.golden.test.ts` |
| [#7 Replace the removed rejection-test command in contributor instructions](https://github.com/adewale/MaintainerBot/pull/7) | `tests/rejections.test.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#10 Bump the github-actions group with 4 updates](https://github.com/adewale/MaintainerBot/pull/10) | 1 |
| [#8 Ground maintenance recommendations in existing work and coverage](https://github.com/adewale/MaintainerBot/pull/8) | 6 |
| [#7 Replace the removed rejection-test command in contributor instructions](https://github.com/adewale/MaintainerBot/pull/7) | 1 |
| [#1 Upgrade Flue 0.3.11 → 0.9.1](https://github.com/adewale/MaintainerBot/pull/1) | 13 |
