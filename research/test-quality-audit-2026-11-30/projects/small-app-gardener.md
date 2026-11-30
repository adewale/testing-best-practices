# adewale/small-app-gardener

The root dataset fails the project's nonempty check, and the committed website copy is byte-identical. The refresh workflow omits that test. In offline collection, changing the quotes around one eligible link removed its app from both output files while all 14 tests passed. Those tests also accepted an injected undercount in the data for the website's Covered Products table.

Frozen default branch `main` at [`5a02c9acccea`](https://github.com/adewale/small-app-gardener/tree/5a02c9acccea2709e83fc4bbc405a455b8653a4b).

## Reviewed scope

The complete tree contains 31 blobs, one root test program with 14 named checks, three GitHub workflows, and an Astro site. Read every root test and all three workflow definitions. Followed Garden link discovery through both persisted files and traced product frequencies to the site's Count column. The source list includes partial reads of the collector, schema, datasets and site modules. Local execution covered the native root scripts and their actual input and output files.

**Root artifact acceptance** — npm test runs npx tsx test.ts (package.json:8). None of the three workflow definitions selects it.

No check runs or workflow runs were returned for the frozen SHA. Locally, npm test on its exact files exited 1 with 13 passed and 1 failed. Each populated fixture reached all 14 checks.

**Collection and website-data handoff** — Scheduled, manual and path-filtered main pushes run --check-apps, collect, copy and conditionally commit (.github/workflows/update-data.yml:37). npm run collect performs the collector-and-copy route locally (package.json:7).

Latest main refresh 46340194754 succeeded on a802a8ec662307314ea48d4c60dc2dc77e9b5f1f. Its check, collection, copy and commit steps succeeded. No run was returned on the resulting frozen SHA. Both CLI modes ran locally with synthetic Fetch responses and real, file-only Git clones. Job and step evidence is in ci.json.

**Astro build and Pages deployment** — Main push or manual build copies apps.json to website/src/data.json, runs the website build, uploads and deploys (.github/workflows/deploy.yml:34).

Latest main run 42037895784 on 312b425e0b21a6d4aba83c3f92ef64229186d50c succeeded at build and failed at Deploy to GitHub Pages. No exact-SHA run was returned. No local build or deployment was attempted.

**Workflow action pinning** — Pull requests, pushes, merge groups and manual runs select the dedicated action-pinning job (.github/workflows/action-pinning.yml:3).

Latest main run 42037895741 succeeded on 312b425e0b21a6d4aba83c3f92ef64229186d50c. No exact-SHA run was returned. This job checks workflow pins.

## Findings and retained proof

### The refresh can commit snapshots that fail the existing acceptance check

The collected root dataset must pass the project's explicit nonempty acceptance check before it becomes website input.

On the unchanged root file, npm test printed 'No apps found in apps.json' and exited 1. Schema validation passed. The two frozen files share Git blob 3881cd7e0f073446eb9ff89496eb8f92dfc19894. A controlled two-app refresh passed 14/14. The successful scheduled update on the parent revision copied and committed data without a test step (.github/workflows/update-data.yml:37–61). The resulting frozen commit changed only lastUpdated in both files.

Expected behavior comes from AGENTS.md:9–17 identifies the collector, root test and website copy. test.ts:50–53 explicitly rejects an empty list. The frozen date and empty list appear in apps.json:2–5 and website/src/data.json:2–5.

Keep the nonempty check and runtime schema validation. Run acceptance on newly collected bytes before copy and commit. Restore an eligible, validated dataset through the collector.

History comparison — known replay — November 26 small-app-gardener-01 identified the nonempty failure and missing refresh gate. Independently rechecked the moved November 30 revision and distinguished its parent workflow receipt.

Evidence classification — witnessed, gate selection.

[.github/workflows/update-data.yml L37](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/.github/workflows/update-data.yml#L37) [website/src/data.json L2](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/data.json#L2) [AGENTS.md L9](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/AGENTS.md#L9) [apps.json L2](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/apps.json#L2) [test.ts L50](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/test.ts#L50)

### A single-quoted Garden link makes a still-listed app disappear

Equivalent HTML quoting on an eligible app link preserves the app's slug through discovery, change reporting and collection.

collect-data.ts:148 matches only double-quoted hrefs. After a two-app seed, changing only moss's href quotes made collect-data.ts:221 report 'Removed apps: moss'. Collection exited 0 and left only fern in both files. All 14 artifact checks passed. The independent membership check exited 1. A scratch-only change accepting either quote restored both rows and passed. Genuine deletion of the anchor correctly produced fern alone.

Expected behavior comes from AGENTS.md:9 describes scraping the Garden and analyzing each linked repository. The fixture supplied the same href and eligible detail for moss in both forms. Python's independent HTMLParser extracted fern and moss from both inputs. Website detail routes come directly from the persisted slugs at website/src/pages/apps/[slug].astro:16–18.

Read Garden links according to HTML attribute semantics. Test named membership through the two CLI modes and copied output, allowing real removals and source reordering. This fixture establishes a parser defect without attributing today's empty snapshot to it.

History comparison — related mechanism — November 26 small-app-gardener-01 covered a different link-path change that dropped all rows and proposed checking named slugs. The November 29 'A detail-page outage removes a previously listed app' witness lost a row after discovery. This run reached a false removal during index parsing with healthy detail inputs.

Evidence classification — witnessed, product behavior.

[website/src/pages/apps/[slug].astro L16](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/pages/apps/%5Bslug%5D.astro#L16) [collect-data.ts L148](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/collect-data.ts#L148) [collect-data.ts L221](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/collect-data.ts#L221) [AGENTS.md L9](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/AGENTS.md#L9)

### Covered Products can undercount a shared product while every artifact check passes

Each app contributes one count to each product it uses. Shared products must count every contributing app.

The unmodified collector wrote Workers 2, D1 1 to both files. A scratch change at collect-data.ts:983–986 assigned 1 for each encountered product. The correct two per-app product lists persisted, while both summaries reported Workers 1, D1 1. npm test passed 14/14 and the independent frequency check exited 1. schema.ts:486–492 checks the product summary's container. test.ts:87–113 checks app and testing/CI totals. Reversing source order preserved the counts. Removing moss legitimately changed Workers to 1.

Expected behavior comes from website/src/pages/index.astro:49–51 sorts summary.cloudflareProducts by frequency and website/src/pages/index.astro:235–249 labels and renders the Count column. test.ts:145–152 requires Workers on each app. Both fixture repositories contributed Workers and only fern's detail supplied a D1 tag.

Add an independent fixture expectation for the populated product histogram at the collector boundary. Preserve row-level Workers checks, schema checks and total checks. The unchanged implementation produced the expected counts.

History comparison — unmatched in reviewed history — November 26 small-app-gardener-03 tested popularity weights and rank. The November 29 metadata-outage section tested score reset after an unavailable lookup. Neither covered product frequency aggregation or its displayed count.

Evidence classification — witnessed, missed fault.

[website/src/pages/index.astro L49](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/pages/index.astro#L49) [website/src/pages/index.astro L235](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/pages/index.astro#L235) [collect-data.ts L983](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/collect-data.ts#L983) [schema.ts L486](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/schema.ts#L486) [test.ts L145](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/test.ts#L145) [test.ts L87](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/test.ts#L87)

## Executed checks

**Baseline** — npm test and replay exited 1. Only 'apps.json has apps' failed, with 'No apps found in apps.json'. The schema check passed. Root and website each had zero apps.

```text
From evidence/public/small-app-gardener run python3 replay.py frozen (npm test on pinned root files).
```

**Control** — All commands and replay exited 0. Both snapshots contained fern and moss. Per-app product sets yielded Workers 2 and D1 1. All 14 artifact checks passed.

```text
From evidence/public/small-app-gardener run python3 replay.py normal (tsx collect-data.ts --check-apps, npm run collect and npm test on the two-anchor fixture).
```

**Fault** — Both CLIs and npm test exited 0, reporting a removal and then 14 passes. Both files contained only fern. HTMLParser still found both slugs. The independent membership check made replay exit 1.

```text
From evidence/public/small-app-gardener run python3 replay.py mixed (change only the quoting on moss's href after seeding fern and moss).
```

**Control** — Both named apps survived, no removal was reported, all 14 artifact checks passed, and replay exited 0.

```text
From evidence/public/small-app-gardener run python3 replay.py repaired (same mixed-quote fixture after a scratch-only parser change).
```

**Allowed** — The CLI correctly announced the removal. Both snapshots had fern alone, with Workers 1 and D1 1. All commands and replay exited 0.

```text
From evidence/public/small-app-gardener run python3 replay.py removed (remove moss's anchor completely after seeding both).
```

**Allowed** — Both app identities and both expected product counts survived in both snapshots. All commands and replay exited 0.

```text
From evidence/public/small-app-gardener run python3 replay.py reordered (reverse card order and add title attributes).
```

**Fault** — Both CLIs and npm test exited 0. Both correct per-app product lists persisted and all 14 repository tests passed. Workers was 1 instead of 2 in each summary, so the independent frequency check and replay exited 1.

```text
From evidence/public/small-app-gardener run python3 replay.py frequency-fault (scratch collector sets an encountered product's count to 1).
```

## Invariant owner and independent checks

fetchGardenSlugs owns interpreting Garden index links (collect-data.ts:142–160). Parse href attributes once and deduplicate canonical slugs there. The completed row list cannot establish whether discovery missed a link, so keep an independent provider-shaped fixture plus artifact validation before publication. The collector already deduplicates products within each app (collect-data.ts:1092–1110) and derives the frequency map from finalized rows (collect-data.ts:1158). Keep that single calculation and verify cross-row counts independently at the serialized boundary. A fixed live app count would reject legitimate removals.

## Proposed pull requests

### Create · Preserve eligible Garden links and validate the snapshot before publication

The collector and refresh workflow own discovery and handoff. Extend the previously proposed link-compatibility repair with two named eligible details, both HTML quote forms, and one genuine removal. Check the reported changes and named membership in both output files. Run the existing artifact validator before the refresh can commit.

The frozen inventory lists no open PRs. This combines the related discovery witness with the November 26 publication proposal under the same owner.

### Create · Check Covered Products counts against a two-app collection

The summary producer owns frequency calculation. Reuse two offline app records with overlapping products. Assert Workers 2 and D1 1 at the serialized boundary and permit reordered rows. The demonstrated reset-to-one fault must fail.

The frozen inventory lists no open PRs.

## Limits

- The fixture used local Fetch responses and file-only Git clones. The markup received by the scheduled job and today's live number of eligible apps remain unverified.
- Local execution used Node 24.22.3 and copies of the existing lockfile-matching tsx 4.21.0 installation. The workflows request Node 20. Astro rendering, deploy, scoring, prompt behavior and other repository-classification rules were outside the executable sample.

## Tooling observation

A real removal and a harmless quote change produced the same successful commands and the same surviving app. Comparing both published files with identities from an independent HTML parser distinguished them. Comparing per-app product evidence with serialized counts then isolated a second fault without treating a missing app as an aggregation error.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [AGENTS.md](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/AGENTS.md) | `e53e22d61e4a2b5fdfb337617d7e468dd9b09254` |
| [README.md](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/README.md) | `4ad228fce87a71d3350583dd5d5f52e31e564a5a` |
| [package.json](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/package.json) | `1901737918f05f83c43dcac0534e7b4622c754e4` |
| [package-lock.json](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/package-lock.json) | `fcdd41eb91503693b13d3ed00df55d95a270fefc` |
| [test.ts](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/test.ts) | `2ced47f26f2f2e665d648462f3b11483474012bd` |
| [schema.ts](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/schema.ts) | `a0855cde1d4857def658b7d80e0d28d98732414d` |
| [collect-data.ts](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/collect-data.ts) | `50fb6327b34e4480a0126658d8ff6c046185fe2c` |
| [apps.json](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/apps.json) | `3881cd7e0f073446eb9ff89496eb8f92dfc19894` |
| [.github/workflows/update-data.yml](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/.github/workflows/update-data.yml) | `ad58c1d3d9c5665cabd1ba1daa0a51d0b0140c3c` |
| [.github/workflows/deploy.yml](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/.github/workflows/deploy.yml) | `2cae81895674971fd33ce440a8d3507e5fb4b1fd` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [website/package.json](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/package.json) | `04858765df13c6cbbe9c08c776046a605922f44e` |
| [website/src/data.json](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/data.json) | `3881cd7e0f073446eb9ff89496eb8f92dfc19894` |
| [website/src/lib/scores.ts](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/lib/scores.ts) | `cf5e073f992b3412011ef91d02081eba752fe6fd` |
| [website/src/lib/improvement-prompt.ts](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/lib/improvement-prompt.ts) | `af8c2d670125c913b117ba8f6cf0eca08afb1460` |
| [website/src/pages/index.astro](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/pages/index.astro) | `df4d93e6a04f145742599bd97d9e89bd5d97b475` |
| [website/src/pages/apps/[slug].astro](https://github.com/adewale/small-app-gardener/blob/5a02c9acccea2709e83fc4bbc405a455b8653a4b/website/src/pages/apps/%5Bslug%5D.astro) | `091eded105afbe04087f0032ee00ee640fe4715c` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [ci.json](../evidence/small-app-gardener/ci.json) | `5318ca535b894537fc76b4194a83f7390529e3e6ab3c29187eae72a46a276b23` |
| [frequency-fault.log](../evidence/small-app-gardener/frequency-fault.log) | `1ecb1fe6a0a018d3f43408657fa1799f4f87affd985230a8def06f3182512406` |
| [frozen.log](../evidence/small-app-gardener/frozen.log) | `0923c5d826577c5384dba6a51e5173e40ee29ba61e648e4eca820a15f4ec40e3` |
| [mixed.log](../evidence/small-app-gardener/mixed.log) | `1af16c70592b5c7b19f2797ac8ba2e73df375a53b1d703e3021e69123eb4eaa1` |
| [normal.log](../evidence/small-app-gardener/normal.log) | `45f2d4a401af094ad73a481326e76eaeea1d55cf9108ad8c519910d6b4813659` |
| [removed.log](../evidence/small-app-gardener/removed.log) | `577b85502eb395b4de9ecc74642415665075c7d304c586c6520d1dc51a795b0f` |
| [reordered.log](../evidence/small-app-gardener/reordered.log) | `272a459ea114f336946b50424e1ba69077b60fff3636a780fd992aef21d717cd` |
| [repaired.log](../evidence/small-app-gardener/repaired.log) | `45f2d4a401af094ad73a481326e76eaeea1d55cf9108ad8c519910d6b4813659` |
| [replay.py](../evidence/small-app-gardener/replay.py) | `2f1de1228fcab4c6aa7eea76ae8aceee2da870b9ebec55cbc82974bcf502c203` |

The GitHub snapshot returned no check-run records for the frozen commit.
