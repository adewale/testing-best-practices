# adewale/flux-search

The pinned search route correctly promotes an issue with two matching semantic chunks. Removing only the score addition left its debug label intact and passed all 28 selected existing checks, even though the wrong issue ranked first. A two-issue route test detected the regression. The neighboring topic-promotion tests already detect a missing score addition.

Frozen default branch `main` at [`14b354c7eb27`](https://github.com/adewale/flux-search/tree/14b354c7eb27dc394fb16e82e2804f274ebc71d2).

## Reviewed scope

The frozen tree contains 509 blobs and 101 test entry files: 81 offline Vitest unit files, four corpus files, nine opt-in live files, five Playwright specs and two shell browser drivers. Selected deterministic promotions because the search route sorts before it paginates. Ran four complete unit files and one named property from a fifth. Inspected examples from the live relevance and threshold suites for their distinct deployment contract.

**Offline Vitest unit and corpus CI** — On main pushes and pull requests targeting main, the test job runs npm test and typecheck (.github/workflows/ci.yml:23). The unit project includes offline tests and the corpus project selects test/corpus-*.test.ts. Both load the network guard (vitest.config.ts:19, vitest.config.ts:29).

At 14b354c7eb27dc394fb16e82e2804f274ebc71d2, main CI run 42037388297 and its test job 127278955787 succeeded on 2026-11-05. That was also the latest captured main CI run. Locally the selected 27 tests across four files and the 100-example rank property passed.

**Offline search route and external relevance** — The selected unit entry uses searchRoute over Hono and node:sqlite FTS5, with controlled Workers AI and Vectorize results (test/helpers-search-route.ts:27, test/helpers-search-route.ts:59, test/helpers-search-route.ts:67). The distinct deployment entry is SEARCH_URL=<deployment> npm run test:live (vitest.live.config.ts:5).

Ran the offline route against the pinned implementation, the omitted bonus and a permitted equivalent implementation. The opt-in deployed suite has no exact-revision run in the captured workflow data. Its fixed corpus expectations include the top result for “decision treadmill” and “unstuck” (test/live/relevance.test.ts:31, test/live/relevance.test.ts:44).

## Findings and retained proof

### A search result can report a multiple-chunk bonus and receive no promotion

With other signals held fixed, a second qualifying semantic chunk adds 0.75 to its issue's fusion score. For adjacent vector-only candidates under default weights, this moves the second candidate ahead of the first.

The test at test/hybrid-ranker.test.ts:139 passes one issue and asserts only its debug label at line 152. The 100-example property at test/audit-fixes.test.ts:191 checks numerical types and sorting of the emitted scores at lines 223 and 229. The score and label have separate statements (src/lib/hybrid-ranker.ts:168). Deleting only the score addition passed both checks and all four selected files. GET /search still labeled the two-chunk result multi_chunk_support but ranked it second at 0.013095, behind 0.013415. The pinned route ranked it first at 0.763095. The same route returns the sorted IDs to clients (src/routes/search.ts:218, src/routes/search.ts:232).

Expected behavior comes from The ranking specification names the +0.75 bonus (specs/flux.spec.md:94). The architecture specifies at least two semantic chunks from one issue (docs/architecture.md:242) and the default fusion formula (docs/architecture.md:226). With one chunk each, rank 1 beats rank 2 by about 0.00032. A second qualifying chunk therefore reverses their order. The expected issue IDs were written from those rules.

Add the one-chunk/two-chunk reversal through the existing offline search-route fixture. Retain the label assertion for the debug response. Keep the named property only for the numerical and sort guarantees it actually asserts, or strengthen it with paired inputs if it is to claim the effect of a boost.

History comparison — unmatched in reviewed history — November 26 flux-search-03 accepted HTTP success without comparing response documents and flux-search-05 counted a hand-maintained schema list. The other November 26 items covered upgrade, rebuild identity and rail layout. The November 29 page-two URL/display case concerned frontend state. None exercised this chunk-count promotion. Flux Search was outside the November 27 larger-suite replay.

Evidence classification — witnessed, missed fault.

[test/hybrid-ranker.test.ts L139](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/hybrid-ranker.test.ts#L139) [src/lib/hybrid-ranker.ts L168](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/lib/hybrid-ranker.ts#L168) [test/audit-fixes.test.ts L191](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/audit-fixes.test.ts#L191) [docs/architecture.md L242](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/docs/architecture.md#L242) [docs/architecture.md L226](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/docs/architecture.md#L226) [src/routes/search.ts L218](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/routes/search.ts#L218) [src/routes/search.ts L232](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/routes/search.ts#L232) [specs/flux.spec.md L94](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/specs/flux.spec.md#L94)

### Topic-promotion tests catch the missing arithmetic

An issue carrying the matching query topic can overtake an issue with better lexical rank. The topic bonus also adds to a co-matched issue's existing score.

test/topic-boost.test.ts:40 requires issue b to rank first, and test/topic-boost.test.ts:78 compares the same candidate with and without a matching topic. Removing the score addition at src/lib/hybrid-ranker.ts:162 while preserving the label made both existing tests fail. The first result changed from b to a and the scores in the second comparison were both 1.2878048780487805.

Expected behavior comes from The route promises to promote thematic matches above incidental lexical hits (src/routes/search.ts:180). The ranking table specifies the topic bonus (docs/architecture.md:240). The two test issues have distinct IDs and only the lower-ranked lexical result carries the topic.

Retain the existing issue-order and score-difference assertions. They exercise the promotion and its interaction with another ranking signal.

History comparison — no finding — This is a positive decision about the ranker. The November 26 retained tests covered API response fields, seeded FTS matches, queue recovery and browser request ordering.

Evidence classification — retained, positive control.

[src/lib/hybrid-ranker.ts L162](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/lib/hybrid-ranker.ts#L162) [test/topic-boost.test.ts L40](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/topic-boost.test.ts#L40) [test/topic-boost.test.ts L78](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/topic-boost.test.ts#L78) [docs/architecture.md L240](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/docs/architecture.md#L240) [src/routes/search.ts L180](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/routes/search.ts#L180)

## Executed checks

**Baseline** — The pinned sources passed 27 existing tests in four files, the targeted property, and the additional offline route test (all inner exits 0). With one qualifying chunk each the order was [single, multiple]. With a second chunk on multiple the order became [multiple, single].

```text
From the audit root: python3 evidence/public/flux-search/controls.py --variant baseline
```

**Fault** — Omitted only score += BOOSTS.multiChunkSupport in the scratch copy. Existing focused files passed 27/27 and the selected property passed (exits 0). The route test exited 1: expected [multiple, single], received [single, multiple]. Both returned IDs remained vector matches and multiple retained its bonus label.

```text
From the audit root: python3 evidence/public/flux-search/controls.py --variant fault
```

**Allowed** — Changed integer chunkCount > 1 to chunkCount >= 2 in isolation. All three commands exited 0 with both expected identity orders and the same reported scores as baseline. searchVectorize constructs the count from the number of accepted chunks (src/lib/vector-search.ts:118).

```text
From the audit root: python3 evidence/public/flux-search/controls.py --variant allowed
```

**Control** — Omitted only score += BOOSTS.topicMatch in a separate copy. The existing topic-boost file exited 1 with two failed assertions and two passing tests. Its expected winner and its additive-score comparison each detected the fault.

```text
From the audit root: python3 evidence/public/flux-search/controls.py --variant topic-keeper
```

## Invariant owner and independent checks

searchVectorize creates the chunk count from qualifying provider rows and assigns retrieval ranks (src/lib/vector-search.ts:64, src/lib/vector-search.ts:118). rankResults owns the score and debug explanation. If this code is refactored, it can record each applicable named contribution once and derive its score and label from that record. The ranking rule still needs an independent issue-order test. Provider grouping, filtering, and the deployed corpus checks have separate responsibilities.

## Proposed pull requests

### Create · Verify that a second matching chunk promotes its issue in search results

Use the existing Hono/SQLite search fixture with two seeded issues and controlled vector chunks. Assert the two issue IDs before and after adding the second hit to the lower-ranked issue. The new example rejects loss of the bonus and accepts an equivalent count predicate. It fits the existing offline unit project.

Both frozen open PR heads and complete path lists were verified. #33 changes article/rail browser geometry, its Playwright configuration, CI routing and the old CSS check. #31 changes only package.json and package-lock.json. Neither touches hybrid ranking or its tests.

## Limits

- The local executions used Node 24.22.3 and isolated copies of cached Vitest 4.1.11, Vite 8.3.4, Hono 4.13.13 and fast-check 4.9.0. CI uses Node 22. The complete unit/corpus suite and typecheck were covered by the frozen CI receipt and were not rerun locally.
- The route test establishes ranking for controlled semantic hits with real Hono, SQLite FTS5 and provider doubles. Deployed embeddings, live corpus relevance and browser rendering were outside the executed scope. The fault-survival claim covers the 28 selected checks.

## Tooling observation

For a ranker, record how many distinguishable candidates can move and who supplied their expected order. A one-row label and a property that compares the ranker's own sorted scores both passed after a score term disappeared. A second candidate and an independently predicted order exposed the difference through the existing offline route.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/.github/workflows/ci.yml) | `9f44436125b54c05f5a79f23cc2889dbd8421732` |
| [CLAUDE.md](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/CLAUDE.md) | `be5d601d09c12403dd2751e04ad54f96fc8a701f` |
| [package.json](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/package.json) | `6103b82fcaa25193579833d7738a62366752fbee` |
| [package-lock.json](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/package-lock.json) | `207f9b6189b86c0105e795b924b1805da0596353` |
| [vitest.config.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/vitest.config.ts) | `3eb1128330fd789b0cf3074cfed60a016fb019cf` |
| [vitest.live.config.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/vitest.live.config.ts) | `3cab61c5e41f2878d152081544acd6f33da87b8d` |
| [tsconfig.json](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/tsconfig.json) | `01345c20396e642c309618b4b3701379cd7dadfb` |
| [docs/search.md](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/docs/search.md) | `9886f5f21421d434e745d8a4d114022511df11e5` |
| [docs/architecture.md](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/docs/architecture.md) | `645d0e1f3c51a392add0dffe03d910f9d3c4170e` |
| [specs/flux.spec.md](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/specs/flux.spec.md) | `91a3d5b68505576be142b26154b5104817acfa1d` |
| [src/lib/hybrid-ranker.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/lib/hybrid-ranker.ts) | `856461c824d142cae38458c9bc74518e26e2560c` |
| [src/lib/vector-search.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/lib/vector-search.ts) | `5c133b27ab507e8680f31f40ab5638a67773c5a6` |
| [src/routes/search.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/src/routes/search.ts) | `85a27c3e17c8469e711a753c88446c9a4b1b9eee` |
| [test/hybrid-ranker.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/hybrid-ranker.test.ts) | `ab403114131141886a426527d3364fa8646873bf` |
| [test/audit-fixes.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/audit-fixes.test.ts) | `9087b3465aac22c4b11fb146894640f81d4b4ed1` |
| [test/topic-boost.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/topic-boost.test.ts) | `f41f69ffdccc388a4dc08a8009af0c0f84859b15` |
| [test/semantic-threshold.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/semantic-threshold.test.ts) | `eefa8d050c5d974673c507bb0d9cfb277d99a3dd` |
| [test/vector-search.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/vector-search.test.ts) | `6e0ff959a935c50891d9cf4499e9786fb8ddce34` |
| [test/properties.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/properties.test.ts) | `4536f612df2c992ee40a999680eb781dd8d2029c` |
| [test/helpers.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/helpers.ts) | `295ba5ade5de7f529715c4396091888bb77ecba5` |
| [test/helpers-d1.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/helpers-d1.ts) | `492f7c18101ca9dbcd705619c5cc207bee666783` |
| [test/helpers-search-route.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/helpers-search-route.ts) | `7a7acd03ef5a192fe6df3404732398ab733cef09` |
| [test/setup/no-network.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/setup/no-network.ts) | `19598724d82fcb82ea3532992e92dd4875070972` |
| [test/live/relevance.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/live/relevance.test.ts) | `d01132210c6ed344e9264d3931df4b582f779dd3` |
| [test/live/semantic-threshold.test.ts](https://github.com/adewale/flux-search/blob/14b354c7eb27dc394fb16e82e2804f274ebc71d2/test/live/semantic-threshold.test.ts) | `16fbfcf9ed15612ba07cb4719e5d77ea48bc5b0a` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [controls.py](../evidence/flux-search/controls.py) | `938a8199b130bb73f0b2c52e8295345b82c4af932e05988d74a0bd2b9514b0a2` |
| [multiple-chunks.test.ts](../evidence/flux-search/multiple-chunks.test.ts) | `a84b3a98758e1bfc102c0d48256434d28bced577c77a6c0b22de607b27038bfe` |
| [runs.log](../evidence/flux-search/runs.log) | `0a0462df1eee124678f446eb88c46c9b13f3a2c124f08a59951941a38db11c3a` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Action pinning](https://github.com/adewale/flux-search/actions/runs/42037388272) | push | success |
| [CI](https://github.com/adewale/flux-search/actions/runs/42037388297) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#33 Check article and topics-rail geometry in a local browser](https://github.com/adewale/flux-search/pull/33) | 4 |
| [#31 Bump the development-dependencies group across 1 directory with 7 updates](https://github.com/adewale/flux-search/pull/31) | 2 |
