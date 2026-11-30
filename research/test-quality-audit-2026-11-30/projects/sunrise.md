# adewale/sunrise

Fifteen checked-in Workers tests passed. Two ordinary cases failed through the production scanner and migrated D1. Redelivering one of two queued changes made Runs report completion with the other change still pending. Updating and then resolving one review request left an evidence row pointing to an action item that never existed.

Frozen default branch `main` at [`360f413b742b`](https://github.com/adewale/sunrise/tree/360f413b742b7e95d2b856044cca49a9bcea8e32).

## Reviewed scope

The frozen tree contains 407 blobs, including 15 Vitest test files. The local sample ran four checked-in Workers files covering queue delivery, discovery, reconciliation and enrichment. Two audit fixtures traced the queue through the Runs JSON route and the review lifecycle through the evidence tables. Browser, release, hosted provider and deployment behavior were outside the local execution sample.

**Workers, D1 and queue lifecycle** — npm run test -- --project workers test/queue.test.ts test/queue-roundtrip.test.ts test/scanner.test.ts test/enrichment.test.ts. vitest.config.ts:18 selects workerd and test/setup.workers.ts:23 resets and migrates D1 before each test.

15 of 15 selected checks passed locally using Node 24.22.3, Vitest 4.1.11 and the frozen npm lockfile's installed dependencies. CI on main runs npm run verify under Node 22. Its latest main CI run 42037964942 used this exact SHA and the verify job 127280948859 succeeded on November 5. The more recent November 26 runs were Dependabot jobs.

**Node and browser project** — vitest.config.ts:36 enrolls two Chromium navigation/smoke files and the D1 retry and version files. .github/workflows/ci.yml:26 installs Chromium before npm run verify.

The exact-SHA hosted verify job succeeded. This project and the full verify command were not rerun locally.

## Findings and retained proof

### An updated review leaves an evidence row without a parent

Evidence recorded for a refreshed review request must refer to its persisted action item. Resolving the request removes its card and associated evidence.

Two complete review-request searches returned the same PR with different ordinary update times and titles. The card kept its original ID and displayed the new title. Only one of two evidence rows joined to that card. A complete empty search then left zero cards and one orphan. The one-version control finished with zero cards and zero evidence. src/scanner.ts:135 retains the action ID on conflict while src/scanner.ts:137 uses the incoming change ID for evidence. test/scanner.test.ts:240 seeds old cards directly, and its survivor check at test/scanner.test.ts:251 never joins their evidence. The dashboard reads embedded evidence from the card at src/app.tsx:377. The witnessed impact is durable storage and cleanup.

Expected behavior comes from specs/sunrise-github-dashboard-spec.md:1006 pairs upserting an action with writing its evidence. migrations/0001_initial.sql:7 names the parent action_item_id. src/scanner.ts:174 explicitly deletes evidence by the persisted action's ID when a complete search resolves it.

Extend the scanner lifecycle test through a real update and resolution. Make the upsert return the stored ID for its evidence write and account for existing orphan rows. Using the returned ID in scratch restored the expected join and cleanup.

History comparison — related mechanism. November 23 PR #4 repaired a different persisted-ID handoff, from the github_changes upsert to queued work. November 26 sunrise-03 saw repeated evidence for one delivery. Neither exercised an evidence row with an absent parent after a normal update, and the November 29 queue-credit section addressed run ownership.

Evidence classification — witnessed, product behavior.

[specs/sunrise-github-dashboard-spec.md L1006](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/specs/sunrise-github-dashboard-spec.md#L1006) [migrations/0001_initial.sql L7](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/migrations/0001_initial.sql#L7) [test/scanner.test.ts L240](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/scanner.test.ts#L240) [test/scanner.test.ts L251](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/scanner.test.ts#L251) [src/scanner.ts L174](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L174) [src/scanner.ts L135](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L135) [src/scanner.ts L137](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L137) [src/app.tsx L377](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx#L377)

### One redelivery marks two queued candidates complete

Processing the same queued change twice must leave progress and materialized evidence equivalent to processing it once.

The producer emitted two distinct changes. The real consumer acknowledged the first message twice, with the same message ID and second attempt set to 2. D1 held one pending change, one card and two evidence rows. The Runs JSON route nevertheless reported 'Manual refresh completed. Processed 2 of 2 GitHub events.' Delivering both distinct messages instead left zero pending and two cards. src/scanner.ts:137 appends evidence on every delivery and src/scanner.ts:140 credits the run again. test/queue-roundtrip.test.ts:50 delivers each message only once. Both audit scenarios used those production boundaries.

Expected behavior comes from specs/sunrise-github-dashboard-spec.md:1567 explicitly includes a duplicate delivery. Its acceptance condition at specs/sunrise-github-dashboard-spec.md:1574 requires idempotence. src/app.tsx:305 reads the processed count for the Runs notice.

Add a redelivery before the other candidate in the existing round trip and assert the persisted work, evidence and intermediate Runs notice. Give completion a durable per-run/per-change identity. A scratch terminal-state guard passed this sequential witness. Concurrent or interrupted settlement requires stronger storage guarantees.

History comparison — known replay. November 26 sunrise-03 documented the same duplicate-before-second failure. November 29's section 'A later scan takes credit for an earlier scan's queue delivery' used two scans and no duplicate delivery. November 23 PR #5, incorporated into #4, strengthened exact acknowledgments and mixed-batch failures.

Evidence classification — witnessed, product behavior.

[specs/sunrise-github-dashboard-spec.md L1567](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/specs/sunrise-github-dashboard-spec.md#L1567) [specs/sunrise-github-dashboard-spec.md L1574](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/specs/sunrise-github-dashboard-spec.md#L1574) [test/queue-roundtrip.test.ts L50](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue-roundtrip.test.ts#L50) [src/scanner.ts L137](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L137) [src/scanner.ts L140](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L140) [src/app.tsx L305](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx#L305)

### Keep the queue identity, acknowledgment and count assertions

Each distinct delivery must refer to persisted work, receive the correct acknowledgment or retry, and advance progress by one when completed.

Doubling the progress increment at src/scanner.ts:148 made five native checks fail. The round trip reported 4 processed for 2 candidates at test/queue-roundtrip.test.ts:68, and the mixed batch reported 2 for one completed change at test/queue.test.ts:44. Publishing each candidate in its own permitted sendBatch call kept all 15 selected tests green.

Expected behavior comes from test/queue-roundtrip.test.ts:43 compares message IDs with stored change IDs, test/queue-roundtrip.test.ts:63 checks acknowledgments, and test/queue.test.ts:38 names the sole message to retry.

Retain the existing distinct-message and mixed-failure cases alongside the redelivery case. Keep exact D1 outcomes and allow legal batch partitioning.

History comparison — no finding. The November 23 PR #5 queue assertions were incorporated into #4. The current fault confirms their sensitivity to incorrect progress even though redelivery needs a separate case.

Evidence classification — witnessed, positive control.

[test/queue-roundtrip.test.ts L43](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue-roundtrip.test.ts#L43) [test/queue-roundtrip.test.ts L63](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue-roundtrip.test.ts#L63) [test/queue-roundtrip.test.ts L68](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue-roundtrip.test.ts#L68) [test/queue.test.ts L38](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue.test.ts#L38) [test/queue.test.ts L44](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue.test.ts#L44) [src/scanner.ts L148](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L148)

## Executed checks

**Baseline** — Exit 0. The configured Workers runner passed 15 tests in four checked-in files against freshly migrated D1.

```text
From evidence/public/sunrise, python3 controls.py baseline /tmp/sunrise-current-audit-1bmzja02/node_modules
```

**Control** — Exit 0. Distinct deliveries completed two candidates, and a single-version review left no evidence after resolution. Both selected controls passed. The name filter excluded the two failure scenarios.

```text
From evidence/public/sunrise, python3 controls.py healthy /tmp/sunrise-current-audit-1bmzja02/node_modules
```

**Baseline** — Exit 1 against pinned production. Two controls passed and two assertions failed. Duplicate delivery yielded 2 processed, 1 pending and a success notice. Updating the same review produced 1 joined row and 1 orphan, which remained after resolution.

```text
From evidence/public/sunrise, python3 controls.py observations /tmp/sunrise-current-audit-1bmzja02/node_modules
```

**Fault** — Exit 1. Five of the 15 checked-in tests rejected double credit, including expected 2, received 4 in the queue round trip.

```text
From evidence/public/sunrise, python3 controls.py fault /tmp/sunrise-current-audit-1bmzja02/node_modules
```

**Allowed** — Exit 0. All 15 native tests accepted sendBatch groups of one in place of groups of ten.

```text
From evidence/public/sunrise, python3 controls.py allowed /tmp/sunrise-current-audit-1bmzja02/node_modules
```

**Control** — Exit 0. The same four audit cases passed after the scratch scanner used the action ID returned by the upsert and skipped an already processed change on sequential redelivery.

```text
From evidence/public/sunrise, python3 controls.py repair /tmp/sunrise-current-audit-1bmzja02/node_modules
```

## Invariant owner and independent checks

The action upsert chooses the durable card ID. Use its returned ID when creating item_evidence, and establish how existing rows can be reconciled before enforcing a parent reference. The producer already supplies runId and changeId at src/scanner.ts:93. A unique completion record for that pair, settled atomically with the effects or used to derive progress, can enforce one credit while allowing rescans. Keep the provider-shaped discovery, D1 joins, queue acknowledgment/retry checks and Runs status as independent boundary tests.

## Proposed pull requests

### Create · Make queue completion idempotent and attach evidence to the persisted action

Own both durable writes in processGithubChange. Extend the Workers tests with one redelivery before another candidate and one changed review followed by resolution. Require honest intermediate Runs progress, one credit per distinct change, attached evidence and complete cleanup. Preserve distinct-message, failure/retry and complete-snapshot assertions.

Open #3 at 3f0dcde05c477e2b09a622cd9c3153d4ef323830 touches src/scanner.ts and test/scanner.test.ts for the People snapshot and discovery reconciliation. Its scanner diff does not change evidence insertion, completion accounting or the queue tests. Open #9 changes only the action versions in .github/workflows/ci.yml.

## Limits

- Queue publication and GitHub responses were local fixtures. The consumer, migrated D1, Workers runtime and Runs JSON handler executed locally. Hosted queue scheduling, concurrent deliveries and crash recovery were not exercised.
- The single-version and updated-review controls use inline discovery processing. The evidence history table was queried directly. The dashboard sources its current evidence from action_items.evidence_json.
- The local tests ran on Node 24.22.3. The workflow specifies Node 22. The full CI and browser results are available only from the recorded hosted run.

## Tooling observation

After a unique-key upsert, exercise a second version of the same subject and join every child row to its parent before and after resolution. Correct card counts and a successful first insert leave this identity error invisible.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/.github/workflows/ci.yml) | `66bc956aa5caf32e26fdd5ba89f0dbc16be0f065` |
| [package.json](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/package.json) | `1a7a15e099dcd1b7742bc2b437073239d73e788d` |
| [package-lock.json](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/package-lock.json) | `5a57fb9f91e45844c6e8327a8bdda4120928f139` |
| [vitest.config.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/vitest.config.ts) | `08d1b9a45e58fa58b93a84bff043257e9f4c9495` |
| [wrangler.jsonc](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/wrangler.jsonc) | `619a954a806aa67df925219fb2554f66d23fcf6d` |
| [README.md](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/README.md) | `f9faed65429febb665a9fb20869f54e6f7f6927e` |
| [specs/sunrise-github-dashboard-spec.md](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/specs/sunrise-github-dashboard-spec.md) | `5e35e26d5c211fd51aa7dc043e313c9af2e2f6bb` |
| [fixtures/github/README.md](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/fixtures/github/README.md) | `5a30d4d2152928ad19b9db9fe1594be39fea51e2` |
| [src/scanner.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts) | `74a7e53985e1b9d16cbd633c4f56c8abb2462bd4` |
| [src/index.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/index.ts) | `1fb5ce0ac67b84ab04aef9489f0de7bb1b7d204f` |
| [src/app.tsx](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx) | `96c2b85a0efc7d575bac17353cc457520a378703` |
| [src/classifier.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/classifier.ts) | `33cc58f65cdc2adf8f5713b4e2ec4c7b0376a572` |
| [src/db.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/db.ts) | `9c4b32cdd9ea94c3cf6b80b11fe66b7ace806e36` |
| [src/types.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/types.ts) | `1613b33e6536fb98952a96435b1ca3e16a30d54d` |
| [app/pages/Runs.tsx](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/app/pages/Runs.tsx) | `dcdc50810a65dcd3f6bf10abf78cf7138f347f12` |
| [migrations/0001_initial.sql](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/migrations/0001_initial.sql) | `b31a9cd556d1fb69bc449e52d0aa8a335a439459` |
| [migrations/0002_inbox_indexes.sql](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/migrations/0002_inbox_indexes.sql) | `d4ff82b825e2f98ef66acb888dad27168f7022ee` |
| [migrations/0003_remove_action_item_priority.sql](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/migrations/0003_remove_action_item_priority.sql) | `612ef120c8bb60f27e1fae7d5e2801eb1742285a` |
| [test/setup.workers.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/setup.workers.ts) | `0e9fb0c9e7dd11bf95c02ff2574766614fbd6c86` |
| [test/queue.test.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue.test.ts) | `643355be310977a0ccae82f74f2ed8864460a074` |
| [test/queue-roundtrip.test.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue-roundtrip.test.ts) | `0803329b0306aa8709c7e6aaf5cefdc5089bbda6` |
| [test/scanner.test.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/scanner.test.ts) | `ba373a358c7e6c51ecbc6157e48eac849a516542` |
| [test/enrichment.test.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/enrichment.test.ts) | `365df2407866bd43d9c320919f928c76c73ead2f` |
| [test/contract.test.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/contract.test.ts) | `329c343eae58ab024a0b2903507a28457b7d882c` |
| [test/refresh.test.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/refresh.test.ts) | `253d71b4d37bde69904eaa34d05f8defc07099f2` |
| [test/browser-globalSetup.ts](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/browser-globalSetup.ts) | `4b00d125bbfb1d07fd56c3f4019c2fcd348db8c1` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [allowed.log](../evidence/sunrise/allowed.log) | `4cade4846e9cc8ba0dae57044600b529fa5b84eac401d9accf6cc0fd4c5940a4` |
| [baseline.log](../evidence/sunrise/baseline.log) | `ffc50d36d19b2edddae93c7277e1148d11278c434661a0e8c2f0e9396914602a` |
| [controls.py](../evidence/sunrise/controls.py) | `d0e56377889475ac4eef12e87c4edb684897333a6479b4bfd628fc5e7472cc01` |
| [fault.log](../evidence/sunrise/fault.log) | `2fdc27826aee9b68537451f9deaa324f1fb177edd12cc86e65344c2d1a0112a6` |
| [healthy.log](../evidence/sunrise/healthy.log) | `811cb7b35ada7b291fe64ce5ce4c92be6625b4297bb957482ca91fbcbc9e7149` |
| [observations.log](../evidence/sunrise/observations.log) | `b2b9c49d08424b3585400c7b6fc526f21f543c30124d6165fc89c35f68a0c83d` |
| [receipts.test.ts](../evidence/sunrise/receipts.test.ts) | `39db910bff512a49b6ddc5ceea0ea243f1d5eb7a9559811e7a90590ce86f4e4f` |
| [repair.log](../evidence/sunrise/repair.log) | `f250bee6ee739cfd82cbf4e361278076e744e2042b82955f97ca5c3909de227f` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node - Update #1732642906](https://github.com/adewale/sunrise/actions/runs/45824034223) | dynamic | success |
| [github_actions in /. - Update #1732642806](https://github.com/adewale/sunrise/actions/runs/45824028051) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node - Update #1716510311](https://github.com/adewale/sunrise/actions/runs/44528252448) | dynamic | success |
| [github_actions in /. - Update #1716510227](https://github.com/adewale/sunrise/actions/runs/44528246962) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node - Update #1698366909](https://github.com/adewale/sunrise/actions/runs/43222239440) | dynamic | success |
| [github_actions in /. - Update #1698366821](https://github.com/adewale/sunrise/actions/runs/43222236872) | dynamic | success |
| [github_actions in /. - Update #1683223565](https://github.com/adewale/sunrise/actions/runs/42037977149) | dynamic | success |
| [github_actions in /. - Update #1683223549](https://github.com/adewale/sunrise/actions/runs/42037977561) | dynamic | success |
| [CI](https://github.com/adewale/sunrise/actions/runs/42037964942) | push | success |
| [Action pinning](https://github.com/adewale/sunrise/actions/runs/42037965077) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Make discovery deduplication deterministic](https://github.com/adewale/sunrise/pull/2) | `test/scanner.test.ts` |
| [#3 Add a People panel for threads waiting on or for other people](https://github.com/adewale/sunrise/pull/3) | `test/scanner.test.ts` |
| [#4 Preserve incomplete GitHub snapshots and repair cost-neutral discovery verification](https://github.com/adewale/sunrise/pull/4) | `test/queue.test.ts`, `test/queue-roundtrip.test.ts`, `test/scanner.test.ts` |
| [#5 Test audit: make queue, cron, session and D1-retry tests catch real bugs](https://github.com/adewale/sunrise/pull/5) | `test/queue.test.ts`, `test/queue-roundtrip.test.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#9 Bump the github-actions group with 2 updates](https://github.com/adewale/sunrise/pull/9) | 1 |
| [#3 Add a People panel for threads waiting on or for other people](https://github.com/adewale/sunrise/pull/3) | 14 |
