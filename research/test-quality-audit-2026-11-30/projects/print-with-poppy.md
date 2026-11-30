# adewale/print-with-poppy

A late provider update with an empty tracking object erased a previously recorded number and URL. The demo worker then captured a second notice saying the parcel had no tracking. The shipment test also passed when a scratch change suppressed every untracked dispatch notice. Both findings belong to shipment reconciliation.

Frozen default branch `main` at [`3033f9b9425f`](https://github.com/adewale/print-with-poppy/tree/3033f9b9425fe82e60484b877a9ac8c4b3107612).

## Reviewed scope

The complete frozen tree has 198 blobs and ten top-level tests/*.test.ts files containing 67 test declarations. The review followed a paid order through provider reconciliation, the SQLite job queue, the order view and captured email. It also sampled the order-page visibility check and the reference client's tracked shipment. The fork assigns all paths to @spenciefy at .github/CODEOWNERS:2. Its two reviewed PRs concern workflows.

**Node tests and build** — On pushes and PRs, check runs npm run check on Node 22, which builds and invokes tsx --test tests/*.test.ts (.github/workflows/ci.yml:18, package.json:10).

Exact SHA and latest recorded main check both passed in run 42037722869. Locally the two unchanged order-copy and receipt files passed all four cases. The shipment test body was also exercised with a seeded order in a reduced runner.

**Cloudflare runtime and reference agent** — The runtime job runs both local Cloudflare drivers after npm run check (.github/workflows/cloudflare.yml:35). The sandbox driver runs its runtime suite and the reference agent (scripts/cloudflare/test.mjs:80). That agent checks shipped status and two captured emails (scripts/agent.ts:218). The simulator supplies a tracking number (server/sandbox.ts:140).

Runtime passed at the exact SHA and on the latest recorded main run 42037722736. The separate deploy job failed on that same run. The local review exercised the shared syncProvider owner exported at workers/adapters/worker.ts:2, without running Wrangler.

**Workflow action pinning** — The separate policy job scans workflow action references (.github/workflows/action-pinning.yml:29).

Check action pins passed at the exact SHA on main in run 42037722758.

## Findings and retained proof

### An empty tracking update erases known tracking and generates a contradictory dispatch notice

Reconciliation preserves a confirmed shipment across incomplete updates. Available tracking remains visible and an unchanged dispatch does not generate another notice.

At server/job-actions.ts:23 an empty tracking object becomes two undefined fields. The spread at server/job-actions.ts:33 overwrites the saved number and URL. The notification key then becomes untracked at server/job-actions.ts:66. On clean pinned code, a Shipped parcel with R7 and a URL followed by a late Processing update with tracking {} still read as shipped, but orderView returned empty tracking and two captured emails existed. One said “This shipment has no tracking number available.” Omitting the tracking property preserved both fields and one notice. Repeating an actual correction to R8 produced one R8 update. The order view exposes the persisted parcel at server/commerce.ts:344.

Expected behavior comes from SPEC.md:11 requires tracking on shipment emails when available. The named late-event test at tests/commerce.test.ts:580 promises one email per shipment. Its UI counterpart treats an empty tracking object as a placeholder at tests/order-copy.test.ts:21. The shared sync owner explicitly preserves shipped state at server/job-actions.ts:31.

Merge meaningful tracking fields at reconciliation before persisting and scheduling notifications. Cover an empty placeholder and a genuine tracking correction. Keep the fresh provider read at server/job-actions.ts:146 and the independent tracking-link validation at server/email.ts:16.

History comparison — unmatched in reviewed history. The November 23 catalogue covers fork PRs #1 and #2, both workflow-only. The November 26 findings print-with-poppy-01 through -03 concerned free-checkout classification, the contribution reserve and migration rollback. The November 29 sections on a delayed demo checkout and a checkout left in the retry queue concern checkout publication and retry policy. Neither records shipment tracking loss.

Evidence classification — witnessed, product behavior.

[tests/order-copy.test.ts L21](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/order-copy.test.ts#L21) [tests/commerce.test.ts L580](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/commerce.test.ts#L580) [server/job-actions.ts L31](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts#L31) [server/job-actions.ts L23](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts#L23) [server/job-actions.ts L33](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts#L33) [server/job-actions.ts L66](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts#L66) [server/commerce.ts L344](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/commerce.ts#L344) [SPEC.md L11](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/SPEC.md#L11)

### The dispatch test accepts zero untracked notifications

Each newly dispatched parcel produces its notification, including one without a tracking number. Repeating the same update leaves the number and content of notifications unchanged.

The final assertion at tests/commerce.test.ts:615 coerces the row returned by SELECT count(*) to true. Suppressing enqueue only for shipments lacking a number left the extracted test body green. Its query returned {n:0} and its predicate still evaluated to true. The clean control returned {n:1} and the same predicate value. Counting actual jobs and captured messages detected the missing untracked notice (one observed, two expected). Reversing the two parcel records on replay preserved both notices.

Expected behavior comes from SPEC.md:11 says untracked shipment emails say so. The fixture at tests/commerce.test.ts:606 contains one tracked parcel and a distinct untracked one. The unchanged repeat is explicit at tests/commerce.test.ts:611.

Use an owned paid-order fixture and assert the number and contents of captured shipment notices after replay. Read the numeric count if asserting the job row. Keep the status checks at tests/commerce.test.ts:591 and tests/commerce.test.ts:613, the independently valuable tracked flow at tests/commerce.test.ts:224 and the UI placeholder checks at tests/order-copy.test.ts:19.

History comparison — unmatched in reviewed history. Neither fork workflow PR nor the November 26 print-with-poppy-01, -02 or -03 findings exercised this shipment count. The November 29 checkout retry section measures attempts on another job type. None of the recorded November 27 larger-suite repairs concerned this repository.

Evidence classification — witnessed, missed fault.

[tests/commerce.test.ts L606](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/commerce.test.ts#L606) [tests/commerce.test.ts L611](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/commerce.test.ts#L611) [tests/commerce.test.ts L615](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/commerce.test.ts#L615) [SPEC.md L11](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/SPEC.md#L11)

## Executed checks

**Baseline** — Pinned files through tsx --test tests/order-copy.test.ts tests/receipt.test.ts on Node 24.22.3 and tsx 4.23.15. All four tests passed, exit 0.

```text
python3 evidence/public/print-with-poppy/replay.py native
```

**Baseline** — The shipment test body copied verbatim from lines 580–620 ran against one seeded paid order and the real SQLite store. It passed with {n:1}, predicate true, two completed jobs and two captures, exit 0.

```text
python3 evidence/public/print-with-poppy/replay.py as-written
```

**Fault** — The scratch filter suppressed untracked dispatch notices. The same test body passed with {n:0}, predicate true and one capture, exit 0.

```text
python3 evidence/public/print-with-poppy/replay.py fault-as-written
```

**Baseline** — The independent two-parcel case with a repeated update recorded one tracked and one untracked message, two completed jobs, exit 0.

```text
python3 evidence/public/print-with-poppy/replay.py counts
```

**Fault** — The independent case against the same scratch filter saw only the tracked message and failed on one job versus two expected, exit 1.

```text
python3 evidence/public/print-with-poppy/replay.py fault-counts
```

**Allowed** — Reversing the parcel order on replay preserved two completed jobs and the expected message contents, exit 0.

```text
python3 evidence/public/print-with-poppy/replay.py reordered
```

**Control** — On pinned code a late update omitting tracking retained R7 and its URL through two replays and left one captured notice, exit 0.

```text
python3 evidence/public/print-with-poppy/replay.py absent
```

**Control** — On pinned code an otherwise identical late update with tracking {} removed R7 and its URL and recorded a second untracked notice for the same parcel. The retention assertion failed, exit 1.

```text
python3 evidence/public/print-with-poppy/replay.py empty
```

**Allowed** — On pinned code an explicit R8 and a new URL replaced R7. Repeating the correction left one notice for each distinct tracking number, exit 0.

```text
python3 evidence/public/print-with-poppy/replay.py updated
```

## Invariant owner and independent checks

syncProvider owns the merge, order write and notification enqueue in one SQLite transaction (server/job-actions.ts:14, server/job-actions.ts:68). Normalize missing fields once there and derive the notification from the merged parcel. The primary key at server/store-schema.ts:3 and INSERT OR IGNORE at server/store-core.ts:65 already prevent duplicates for an identical job key. They cannot identify two different keys as the same unchanged dispatch. Retain the paid-order and provider-ID checks at server/job-actions.ts:17 and the independent URL and rendering checks.

## Proposed pull requests

### Defer · Preserve shipment tracking across incomplete updates and verify untracked dispatch notices

One change at the shipment owner can cover both findings. Acceptance is one persisted R7 notice across empty refreshes, one notice for a genuinely untracked parcel and one new R8 update after a correction. Defer filing on this fork until the maintained application base is identified. Its codeowner is @spenciefy (.github/CODEOWNERS:2), both fork PRs changed workflows, and the November 26 comparison already showed the parent had diverged. The observations apply to the frozen fork.

Open #1 at verified head d571263fc6dd78ef09538ac006983619542480b8 changes only the push event selection in .github/workflows/ci.yml. Its complete changed-path list has no shipment implementation or test. Merged #2 added the action-pinning workflow.

## Limits

- The reduced runner seeded an already-paid order in a fresh real SQLite store and called syncProvider and worker.tick. It bypassed HTTP setup and supplied demo settings directly with a no-op dotenv/config import. It exercised persisted order reads and captured emails. It did not sample real supplier responses, inbox delivery or upstream main.
- The full commerce file, the build and both Wrangler suites were not rerun locally. Hosted evidence is job-level, and the local Node version was 24.22.3 while hosted Node was 22.

## Tooling observation

For an assertion over a SQL aggregate, record the scalar for a missing row as well as the expression's result. The actual runner exposed the same true predicate for counts of zero and one. The captured-email collection supplied a second observable outcome.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/CODEOWNERS](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/.github/CODEOWNERS) | `1c41e94544142bdacc288cf1659213ac56f40149` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [.github/workflows/ci.yml](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/.github/workflows/ci.yml) | `91cc0949d9e343e7278b74a57f5c93630256651f` |
| [.github/workflows/cloudflare.yml](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/.github/workflows/cloudflare.yml) | `d9e05c99b6841060fe21715de73d24dce76d53c3` |
| [README.md](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/README.md) | `50df4228f3846a48e7a4d153562dd2353d4caf03` |
| [SPEC.md](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/SPEC.md) | `18ad08fa683e1d76b9c9ab2c0957d95f0263d614` |
| [docs/PRICING.md](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/docs/PRICING.md) | `2813d477efc1fc2f5c3f55d4c628d9783dd7ce32` |
| [package.json](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/package.json) | `c3fe9bc3cf58d3f77f870181c7b699b89b368411` |
| [scripts/agent.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/scripts/agent.ts) | `ac977fe0645bc1493305a52b55cf71cb747aad1e` |
| [scripts/cloudflare/test.mjs](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/scripts/cloudflare/test.mjs) | `6c41358bbfd7ca12eb10b59c275b29213c8ff785` |
| [scripts/cloudflare/test-production.mjs](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/scripts/cloudflare/test-production.mjs) | `b1c27b57613dc787fba8e253c50fa00617e08f1e` |
| [server/commerce.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/commerce.ts) | `21360ceea60e17674ec162c8339b9367178c7ff2` |
| [server/config.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/config.ts) | `577b0522e57d0a0628cd6e55bdcd803b68e2baf1` |
| [server/config-values.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/config-values.ts) | `51b3ab2d08766adf0eb37aabb45023aca08d3f6a` |
| [server/email.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/email.ts) | `e57582b08f61ac511a24b5222c979b3e83c04da7` |
| [server/job-actions.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts) | `7826b81512d1d4b8dfa4e6f857bbced8016b5480` |
| [server/ordering-method.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/ordering-method.ts) | `b29f411a8b021a74f733e7aa9ad926002ae90a8f` |
| [server/photos.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/photos.ts) | `869285dd00429c32d990cc1d7aa674e8ba8de217` |
| [server/receipt.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/receipt.ts) | `1880b30b76f29c8fea4cddf31eb49b084e7cdfe6` |
| [server/retention.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/retention.ts) | `973f5d98077d40365e222b89a639c9ddf47bfb88` |
| [server/routes.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/routes.ts) | `439d1718fb95b9d7fb87cc371af8fd8e7dc53e19` |
| [server/sandbox.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/sandbox.ts) | `ef729202f030c1aeba307caefc392a132267f2ce` |
| [server/store-core.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/store-core.ts) | `11b8dfab96097e1e127732599a135f8fe1e6aa1d` |
| [server/store-schema.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/store-schema.ts) | `2afe03bc1456cacda5666b9117ef99e53725db54` |
| [server/store.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/store.ts) | `b731fd3421466dc50333f6562daa4e5f6b0c78c2` |
| [server/types.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/types.ts) | `902be12dc8908c0f1399993d9485e925efa415b7` |
| [server/worker.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/worker.ts) | `e17776adb976137786fbf7c28b1fa06d7724493b` |
| [src/main.tsx](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/src/main.tsx) | `50531d9443ed1454fd43ad72e83cfe378623fd2e` |
| [src/offer.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/src/offer.ts) | `ea34c31f55401854974255346b23b2150517902d` |
| [src/order-copy.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/src/order-copy.ts) | `092f3000a37370df7b0f7e47ba2886162b14d13b` |
| [tests/commerce.test.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/commerce.test.ts) | `e83dc93df1b62033e6ea00765353cd98fe8ad9c8` |
| [tests/email.test.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/email.test.ts) | `171344bc643b6f2686d7b7ceacf5030a7a70e36d` |
| [tests/order-copy.test.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/order-copy.test.ts) | `9c8fba22291cd213022378b088f5462582f7707d` |
| [tests/receipt.test.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/receipt.test.ts) | `25c0c294139380d36925a7f38dab54454fedc078` |
| [tests/sandbox.test.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/sandbox.test.ts) | `f6d711b7ada469b1b6de5bdcafa15f73c45c2ce3` |
| [workers/adapters/worker.ts](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/workers/adapters/worker.ts) | `361aaef34644b9b5277b9bdbf39e872e54d9a52f` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [fixture.mts](../evidence/print-with-poppy/fixture.mts) | `157259910d6fca17aa724e3b046b5e1f90dd165ceceb86e7f8abb0caa404d9d7` |
| [probe.mts](../evidence/print-with-poppy/probe.mts) | `b5c4956c85f1d7e31ac391ef1055e3f1becb5cdb29dd806bef2dc2b8d3ccade6` |
| [replay.py](../evidence/print-with-poppy/replay.py) | `699c743747d15f6204de4ba392d487edefa83a6036cf14e618cb939a990229a2` |
| [results.txt](../evidence/print-with-poppy/results.txt) | `fde3fb226643db5bb0e1084c3f5d6465384a41c33786ed00cb1d5614e7926a2f` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Action pinning](https://github.com/adewale/print-with-poppy/actions/runs/42037722758) | push | success |
| [CI](https://github.com/adewale/print-with-poppy/actions/runs/42037722869) | push | success |
| [Cloudflare](https://github.com/adewale/print-with-poppy/actions/runs/42037722736) | push | failure |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#1 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/print-with-poppy/pull/1) | 1 |
