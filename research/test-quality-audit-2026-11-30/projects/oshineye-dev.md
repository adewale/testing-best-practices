# adewale/oshineye-dev

Rayner’s catalog sync successfully built a homepage card and project metadata that misquoted a $1.50 bus fare. The project introduction retained the exact amount. The existing scenario-count regression caught removal of its validation guard.

Frozen default branch `main` at [`674bd9bb6676`](https://github.com/adewale/oshineye-dev/tree/674bd9bb6676d2176b40dd95e0c2fb8d33fede07).

## Reviewed scope

The frozen tree contains 1,152 blobs and five Bun test files. The executable sample covers the three Rayner catalog tests, the first Node step in the production build, and its two checked-in HTML inputs. Comparison stops at generated HTML. Export verification, asset staging and HTTP delivery were inspected for their separate responsibilities.

**Catalog generation** — node tools/sync-rayner.mjs is the first command of the build in package.json:6. The focused Bun file in test/rayner-catalog.test.js:20 runs that command as a subprocess.

The pinned CLI ran locally with Node 24.22.3 against the actual project and home pages. Three unchanged catalog cases also ran under a reduced Node test adapter. On the frozen main SHA, the lint job’s Bun suite and build plus handler step passed on November 16, run 43845985760. A coordinator replay with native Bun 1.4.4 passed all three pinned cases and failed the count-guard mutation with 2 passes and 1 failure.

**Export bytes and served responses** — .github/workflows/ruff.yml:29 and .github/workflows/cloudflare-preview.yml:62 select tests, export verification and the local Cloudflare handler. tools/check-cloudflare-site.mjs:49 compares the served branded page with the generated local HTML.

Exact-SHA lint job 133226150849 and Deploy Cloudflare job 133226162004 both succeeded November 16. The latter was a workflow_dispatch. The more recent November 26 main runs were Dependabot. No local handler or live edge was exercised in this review.

## Findings and retained proof

### A literal fare amount is lost from the homepage and project metadata

Render the export’s summary verbatim as homepage card text, and its summary followed by its audience in the project introduction and description metadata.

The three existing catalog cases passed under the reduced Node runner. Their summary literals contain no fare amounts (test/rayner-catalog.test.js:18, test/rayner-catalog.test.js:133 and test/rayner-catalog.test.js:159). On a fresh copy of the actual pages, only product.summary changed to ‘Follow a $1.50 bus fare.’ The production command exited 0. Independently parsing the HTML found card text equivalent to ‘Follow a rayner .50 bus fare.’ and a metadata description starting ‘.50 bus fare.’ The introduction matched the catalog exactly. tools/sync-rayner.mjs:29 and tools/sync-rayner.mjs:111 pass user-visible copy as part of JavaScript’s replacement string. The pinned summary and an ampersand-bearing summary passed in all three locations.

Expected behavior comes from CLAUDE.md:33 requires grounded project descriptions. tools/sync-rayner.mjs:3 assigns copy ownership to the export. site/projects/rayner/catalog.json:5 supplies the summary. test/rayner-catalog.test.js:40 independently expects that fixture’s exact homepage text. The current landing markup illustrates both summary placements at site/projects/rayner.html:7 and site/projects/rayner.html:66.

Insert catalog text as literal data, then assert the decoded card, introduction and metadata for one ordinary price-bearing summary. Keep the independent export and response-byte checks.

History comparison — unmatched in reviewed history. November 23 PR #12 introduced catalog regeneration and contradictory-count proof. PR #19 restored a missing toolchain section and #21 checked its placement. November 26 oshineye-dev-01 and the November 29 section ‘Rayner’s build instructions retain the previous catalog requirements’ concern an install paragraph left stale across successive catalogs. Here the first build with a new summary misquotes it in two outputs. No reviewed entry recorded this literal-copy mechanism.

Evidence classification — witnessed, product behavior, missed fault.

[site/projects/rayner/catalog.json L5](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/site/projects/rayner/catalog.json#L5) [test/rayner-catalog.test.js L40](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js#L40) [test/rayner-catalog.test.js L18](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js#L18) [test/rayner-catalog.test.js L133](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js#L133) [test/rayner-catalog.test.js L159](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js#L159) [site/projects/rayner.html L7](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/site/projects/rayner.html#L7) [site/projects/rayner.html L66](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/site/projects/rayner.html#L66) [tools/sync-rayner.mjs L3](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/sync-rayner.mjs#L3) [tools/sync-rayner.mjs L29](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/sync-rayner.mjs#L29) [tools/sync-rayner.mjs L111](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/sync-rayner.mjs#L111) [CLAUDE.md L33](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/CLAUDE.md#L33)

### Contradictory catalog totals stop the build before either page changes

The version 2 export’s scenario total equals the sum of the scene counts. An inconsistent catalog must stop publication.

The real 44-scene input succeeded at its declared 174 scenarios. Changing only that declared total to 175 made node tools/sync-rayner.mjs exit 1 with ‘Rayner catalog version or counts are inconsistent’. Both HTML file hashes remained unchanged. Removing only the sum comparison at tools/sync-rayner.mjs:9 in scratch made the checked-in assertion at test/rayner-catalog.test.js:119 fail on status 0 under the Node adapter. The other two cases passed.

Expected behavior comes from site/projects/rayner/catalog.json:34 records the totals. test/rayner-catalog.test.js:115 sets a one-scene fixture to two scenarios, then supplies a contradictory six at test/rayner-catalog.test.js:117.

Keep the subprocess failure and page-preservation assertions. They detect an actual guard removal at the maintained entry point.

History comparison — no finding. The contradictory-count check is the existing November 23 PR #12 repair. Its failure on the isolated guard removal is fresh evidence for retaining it.

Evidence classification — retained, positive control.

[site/projects/rayner/catalog.json L34](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/site/projects/rayner/catalog.json#L34) [test/rayner-catalog.test.js L115](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js#L115) [test/rayner-catalog.test.js L117](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js#L117) [test/rayner-catalog.test.js L119](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js#L119) [tools/sync-rayner.mjs L9](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/sync-rayner.mjs#L9)

## Executed checks

**Baseline** — Production CLI 0, comparison 0. The unmodified export’s summary matched in the homepage card, project metadata and introduction.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py baseline
```

**Allowed** — Production CLI 0, comparison 0. ‘Compare train & bus fares.’ appeared as the correct decoded text in all three locations.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py allowed
```

**Control** — Production CLI 0, comparison 1. A valid $1.50 fare was dropped or misquoted in the metadata and homepage card. The project introduction remained correct.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py fare
```

**Fault** — Production CLI 1 on total 175 versus 174 scenarios in the scene data. The error named the inconsistent totals, both page hashes held, and the comparison exited 0.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py count
```

**Baseline** — Node 24.22.3 with the local three-matcher adapter executed all three unchanged cases in test/rayner-catalog.test.js. All passed, exit 0.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py fixture
```

**Fault** — Removing only the scenario-sum comparison in an isolated copy produced one failed, two passed, exit 1. The unchanged test expected a nonzero generator status and received 0 at test/rayner-catalog.test.js:119.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py count-mutant
```

**Baseline** — Native Bun 1.4.4 exited 0. All three pinned catalog tests passed with the repository timezone.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py fixture --bun /workspace/mermaid-skill-comparison-2026-11-27/toolchain/node_modules/bun/bin/bun.exe
```

**Fault** — Native Bun 1.4.4 exited 1. Removing the scenario-total guard failed the existing contradiction case, with two siblings still green.

```text
python3 evidence/public/oshineye-dev/catalog_copy.py count-mutant --bun /workspace/mermaid-skill-comparison-2026-11-27/toolchain/node_modules/bun/bin/bun.exe
```

## Invariant owner and independent checks

The export owns summary text and the sync script owns HTML insertion. A replacement callback can return escaped catalog text as data in the two affected writes. Applying that rule at the writer allows ordinary currency amounts to remain literal. Keep cross-file catalog validation and the independent served-byte checks at the deployment boundary.

## Proposed pull requests

### Create · Preserve literal catalog summaries in the Rayner homepage card and metadata

Update the two replacements in sync-rayner and extend its catalog fixture. A $1.50 fare must agree across the decoded card, project introduction and description metadata while ampersands still round-trip and contradictory counts still fail.

At its verified open head, #30 changes only test/rayner-export.test.js and tools/verify-rayner-export.mjs for generator provenance. PR #1 adds a Swiss Poster page and homepage entry. Neither changes tools/sync-rayner.mjs or its catalog tests. #23 and #27 change workflows.

## Limits

- The full Bun suite, typecheck, Wrangler and production edge were outside local execution. The original three-case run used a reduced Node matcher adapter. A follow-up ran the same unmodified test file natively with cached Bun 1.4.4. The $1.50 fare is a synthetic catalog update exercised locally.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [CLAUDE.md](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/CLAUDE.md) | `05ed8e5dc8a40e0fa546ac99b0eefdddb3ed0957` |
| [package.json](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/package.json) | `f4e499f90f9603e753e8a97ea709f4a4811835ed` |
| [.github/workflows/ruff.yml](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/.github/workflows/ruff.yml) | `ac8526277bed3f3dbd5eb4c7e8b0d247e19480f7` |
| [.github/workflows/cloudflare-preview.yml](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/.github/workflows/cloudflare-preview.yml) | `a19549b3c21038b198842f31d479fff7cb523900` |
| [test/rayner-catalog.test.js](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-catalog.test.js) | `df5dbf684807ba8a0f8f0485bb80d5626273a77b` |
| [tools/sync-rayner.mjs](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/sync-rayner.mjs) | `bd2f3a7439bf420bd072a57d9086e7be10f261f2` |
| [site/projects/rayner/catalog.json](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/site/projects/rayner/catalog.json) | `d35db4cec945316bff6e279a9a8c89f6de0d4061` |
| [site/projects/rayner.html](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/site/projects/rayner.html) | `2a608e2a08b0c196334778eb9a9c6596011c2572` |
| [site/index.html](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/site/index.html) | `813c01dbc893a6a855e81d70373e9208677cb7e3` |
| [test/rayner-curation.test.js](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-curation.test.js) | `d7df4a49eb24d0b06da60b3274012fb65b1eb406` |
| [test/rayner-export.test.js](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/rayner-export.test.js) | `ff0d5d7c7934b906f3587e765ed15a3118562f5f` |
| [tools/verify-rayner-export.mjs](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/verify-rayner-export.mjs) | `c5b1e1716528daf4b9464bfc2ae2652d0f7bb92a` |
| [test/cloudflare-assets.test.js](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/test/cloudflare-assets.test.js) | `b0b9ba43872a638a391747b9268a87fce8361fa0` |
| [tools/prepare-cloudflare-assets.mjs](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/prepare-cloudflare-assets.mjs) | `9c0054c7b65fa92a3df6e7f0ae2658d847ae55cc` |
| [tools/check-cloudflare-site.mjs](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/tools/check-cloudflare-site.mjs) | `e93bd7c604318918cb67c2daa331828202e0d526` |
| [docs/cloudflare-assets.md](https://github.com/adewale/oshineye-dev/blob/674bd9bb6676d2176b40dd95e0c2fb8d33fede07/docs/cloudflare-assets.md) | `dedb303a1ace3c7cd3eedccd5795a1dfc80e79a0` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [bun_matchers.mjs](../evidence/oshineye-dev/bun_matchers.mjs) | `23a4fd29c41e38854ea1fc1391a10879aa8d48bef20c092f03b336ca9cdc6bd2` |
| [catalog_copy.py](../evidence/oshineye-dev/catalog_copy.py) | `5822749e08a3e561235e2cb5b9d05786e33ead51e7a99e1528c51de18cfd3198` |
| [native-bun.json](../evidence/oshineye-dev/native-bun.json) | `06b14363ecb9e0582c16f28719c2ffff41024cc42cc6b5b14e031321e674c1ed` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, astral-sh/setup-uv - Update #1732262345](https://github.com/adewale/oshineye-dev/actions/runs/45791669128) | dynamic | success |
| [github_actions in /. - Update #1732262245](https://github.com/adewale/oshineye-dev/actions/runs/45791663477) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, astral-sh/setup-uv - Update #1716190328](https://github.com/adewale/oshineye-dev/actions/runs/44496120566) | dynamic | success |
| [github_actions in /. - Update #1716190233](https://github.com/adewale/oshineye-dev/actions/runs/44496115791) | dynamic | success |
| [Cloudflare deploy](https://github.com/adewale/oshineye-dev/actions/runs/43845986588) | workflow_dispatch | success |
| [Ruff](https://github.com/adewale/oshineye-dev/actions/runs/43845985760) | push | success |
| [Action pinning](https://github.com/adewale/oshineye-dev/actions/runs/43845985815) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#12 Refresh Rayner pages and generate the gallery from its catalog](https://github.com/adewale/oshineye-dev/pull/12) | `test/rayner-catalog.test.js` |
| [#13 Open Rayner gallery and cache CTA at the start of each lesson](https://github.com/adewale/oshineye-dev/pull/13) | `test/rayner-catalog.test.js` |
| [#19 Publish Hello World and Rayner authoring feature tour](https://github.com/adewale/oshineye-dev/pull/19) | `test/rayner-catalog.test.js`, `tools/sync-rayner.mjs` |
| [#21 Simplify the Rayner landing page: one action, useful facts, authoring links in place](https://github.com/adewale/oshineye-dev/pull/21) | `test/rayner-catalog.test.js`, `tools/sync-rayner.mjs` |
| [#25 Publish Henge and refresh the complete Rayner collection](https://github.com/adewale/oshineye-dev/pull/25) | `test/rayner-catalog.test.js` |
| [#30 Verify Rayner deployment bytes without freezing generator source](https://github.com/adewale/oshineye-dev/pull/30) | `tools/sync-rayner.mjs` |
| [#34 Publish Rayner v2 exports and the Poppy explainer page](https://github.com/adewale/oshineye-dev/pull/34) | `test/rayner-catalog.test.js` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#27 Bump the github-actions group across 1 directory with 3 updates](https://github.com/adewale/oshineye-dev/pull/27) | 2 |
| [#30 Verify Rayner deployment bytes without freezing generator source](https://github.com/adewale/oshineye-dev/pull/30) | 2 |
| [#23 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/oshineye-dev/pull/23) | 1 |
| [#1 Add Swiss Poster Skill project page with interactive slideshow](https://github.com/adewale/oshineye-dev/pull/1) | 19 |
