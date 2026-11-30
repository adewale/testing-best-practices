# adewale/embed.oshineye.dev

The team architecture builder removed an untouched project from the saved catalog and generated registry after a successful one-repository refresh. All 10 Python tests passed. Those tests also accepted a scratch change that stopped manifest discovery after the first readable package and lost a valid workspace project. The pinned builder handled both tested workspace layouts correctly.

Frozen default branch `main` at [`46afa2315151`](https://github.com/adewale/embed.oshineye.dev/tree/46afa2315151797b97d5c349cb2a5da17beea820).

## Reviewed scope

The frozen tree contains 64 files, including one Python test module, four Vitest modules, five Playwright specs and seven screenshot baselines. Reviewed the Python discovery tests, recursive-tree manifest selection, targeted refresh, cache writer, registry consumer and local test selection. Execution covered the complete Python suite and the generator through its main entry with a local GitHub CLI response fixture. The Worker and browser tiers were outside the executed sample.

**Python team architecture discovery** — npm run test:py runs python3 -m unittest discover -s tests -p 'test_*.py'. npm run check includes that command after typecheck and Vitest (package.json:10).

All 10 tests passed on Python 3.12.14, on the pinned source and on the first-manifest scratch fault. The frozen GitHub input returned zero exact-revision check runs and workflow runs, and zero recent main workflow runs. The tree contains no GitHub workflow.

**TypeScript and Vitest** — npm run typecheck and npm test are the first two steps of the opt-in npm run check (package.json:9). Vitest excludes tests/e2e (vitest.config.ts:19).

No exact-revision or recent main workflow receipt returned. Neither command was rerun for this generator sample.

**Chromium embed and gallery checks** — npm run test:e2e uses a local Wrangler server unless BASE_URL is set. The additional behaviour spec is selected explicitly by npm run test:e2e:behaviour (package.json:13, playwright.config.ts:7, playwright.config.ts:27).

README.md:118 documents macOS screenshot baselines and opt-in browser selection. No exact-revision or recent main workflow receipt returned. Browser and screenshot checks were not run.

## Findings and retained proof

### Refreshing one repository removes its untouched sibling from the published catalog

The --repos option refreshes the selected repositories and keeps the others on cache. An unchanged qualifying sibling must remain available after the refresh and subsequent cached build.

tests/test_build_team_architectures.py:197 checks filter grouping, and tests/test_build_team_architectures.py:206 checks reuse for one repo. scripts/build_team_architectures.py:1277 copies the untouched snapshot and skips its project. scripts/build_team_architectures.py:1529 persists the selected results as the whole user inventory. With two unchanged, qualifying repos, an unfiltered build wrote both. A successful --refresh --repos fixture/timer-board retained both included snapshots but published only timer-board. The disk and generated totals both fell from 2 to 1 and stayed at 1 on the next cached build. A scratch merge of the untouched saved project preserved both IDs and totals on the same trace.

Expected behavior comes from scripts/build_team_architectures.py:505 describes this scope. The project-detail route looks up each requested ID in the emitted user list at src/index.ts:438.

Merge selected replacements with the prior complete inventory before deduplication, counting, saving and registry generation. Add the full build, scoped refresh and cached reload to the existing Python tier.

History comparison — known replay. November 26 embed.oshineye.dev-02 and November 29 section “A one-repository refresh removes its untouched sibling” recorded the same publication failure. The November 23 catalogue describes the browser and runner work adopted in merged PR #2 from closed PR #3.

Evidence classification — witnessed, product behavior.

[tests/test_build_team_architectures.py L197](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py#L197) [tests/test_build_team_architectures.py L206](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py#L206) [scripts/build_team_architectures.py L505](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L505) [scripts/build_team_architectures.py L1277](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L1277) [scripts/build_team_architectures.py L1529](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L1529) [src/index.ts L438](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/src/index.ts#L438)

### Package-only discovery tests miss a workspace manifest beyond a plain root package

A repo without Wrangler configuration qualifies when a package in its tree declares a recognized Cloudflare product. Moving that package between ordinary workspace directories preserves its eligibility.

The fixtures at tests/test_build_team_architectures.py:114 and tests/test_build_team_architectures.py:162 omit defaultBranch and patch the legacy lookup. The real listing supplies defaultBranch at scripts/build_team_architectures.py:529 and takes the recursive-tree branch at scripts/build_team_architectures.py:1282. In a scratch copy, stopping scripts/build_team_architectures.py:759 after the first readable manifest kept all 10 native tests green. The real main entry then omitted catalog-tool from both persisted and generated results, while timer-board remained present. The pinned build admitted both projects with the qualifying manifest at apps/server/package.json or packages/worker/package.json.

Expected behavior comes from docs/LESSONS_LEARNED.md:53 specifies recursive repository-tree discovery and docs/LESSONS_LEARNED.md:61 names @cloudflare/agents as sufficient for admission. The fixture declares that exact package in the nested manifest and independently expects an agents node in catalog-tool.

Give the Python discovery tests a GitHub-shaped repo row, a plain root manifest and a qualifying nested manifest. Check the discovered repo ID and product. Preserve the existing dependency-section examples and the cache-reuse assertion at tests/test_build_team_architectures.py:263.

History comparison — unmatched in reviewed history. November 26 embed.oshineye.dev-01 and -02 covered listing failure and scoped publication. The November 29 unavailable-manifest section exercised an exhausted fetch and cached exclusion. Here every provider response succeeded and the seeded change stopped manifest selection early. November 23 PRs #2 and #3 repaired browser assertions and local selection.

Evidence classification — witnessed, missed fault.

[tests/test_build_team_architectures.py L114](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py#L114) [tests/test_build_team_architectures.py L162](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py#L162) [scripts/build_team_architectures.py L529](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L529) [scripts/build_team_architectures.py L1282](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L1282) [scripts/build_team_architectures.py L759](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L759) [docs/LESSONS_LEARNED.md L53](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/docs/LESSONS_LEARNED.md#L53) [docs/LESSONS_LEARNED.md L61](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/docs/LESSONS_LEARNED.md#L61)

### Retain the cached-manifest reanalysis assertion

A forced analysis can recognize a project using manifest bytes already cached for the same blob SHA.

tests/test_build_team_architectures.py:232 supplies an older analysis version and a cached agents manifest with a matching tree entry. The assertions at tests/test_build_team_architectures.py:263 check the actual agents node, inclusion and zero fresh blob fetches. This test passed in the native suite. The separate full-builder trace also recorded zero blob reads on the second, unchanged scoped build.

Expected behavior comes from README.md:77 describes local blob reuse. docs/LESSONS_LEARNED.md:61 gives the meaning of the cached @cloudflare/agents dependency.

Keep the result assertion and the no-refetch check alongside the workspace selection case. They protect local reuse of matching bytes during reanalysis.

History comparison — no finding. The November 26 retained_good_tests entry for tests/test_build_team_architectures.py:232 identifies the same independent behavior.

Evidence classification — retained, positive control.

[tests/test_build_team_architectures.py L263](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py#L263) [tests/test_build_team_architectures.py L232](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py#L232) [docs/LESSONS_LEARNED.md L61](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/docs/LESSONS_LEARNED.md#L61) [README.md L77](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/README.md#L77)

## Executed checks

**Baseline** — Exit 0. The unmodified npm run test:py ran all 10 tests in an isolated copy.

```text
From the audit root, python3 -B evidence/public/embed.oshineye.dev/audit.py sources/embed.oshineye.dev native pinned
```

**Control** — Exit 0. The full build emitted catalog-tool with agents and timer-board with voice. Both the JSON and the generated TypeScript reported 2.

```text
python3 -B evidence/public/embed.oshineye.dev/audit.py sources/embed.oshineye.dev full pinned
```

**Fault** — Contract exit 1. All three builder calls returned normally. After filtering to timer-board and again after reloading, both snapshots remained included, but both published lists contained only timer-board and both totals were 1.

```text
python3 -B evidence/public/embed.oshineye.dev/audit.py sources/embed.oshineye.dev filtered pinned
```

**Control** — Exit 0. Seeding the scoped result with untouched cached projects in a scratch copy kept both projects, product nodes and totals of 2 through refresh and reload.

```text
python3 -B evidence/public/embed.oshineye.dev/audit.py sources/embed.oshineye.dev filtered restore-siblings
```

**Fault** — Exit 0. All 10 native tests still passed when the production tree search stopped after the first readable manifest.

```text
python3 -B evidence/public/embed.oshineye.dev/audit.py sources/embed.oshineye.dev native first-manifest
```

**Control** — Contract exit 1 on the same fault. Only timer-board was admitted. The expected catalog-tool agents node and project disappeared from the saved cache and the imported TypeScript registry.

```text
python3 -B evidence/public/embed.oshineye.dev/audit.py sources/embed.oshineye.dev full first-manifest
```

**Allowed** — Exit 0. Moving the qualifying manifest from apps/server/package.json to packages/worker/package.json preserved both projects, their expected products and both totals.

```text
python3 -B evidence/public/embed.oshineye.dev/audit.py sources/embed.oshineye.dev alternate pinned
```

## Invariant owner and independent checks

discover_user_with_snapshots owns the refresh result. Apply selected results to the complete prior inventory there, including projects available only in an older cache’s project list. Derive the published list and totals from that merged inventory before main writes the cache and registry. Keep GitHub response parsing, blob-SHA matching and registry membership checks as independent boundaries.

## Proposed pull requests

### Create · Preserve untouched team projects on targeted refresh and cover workspace package discovery

The team architecture builder and its existing local Python suite own both changes. A two-project fixture should survive scoped refresh and cached reload. A distinct case should find a recognized product beyond a plain root package and pass if that package moves between workspace directories.

No open PRs in the frozen inventory. Historical PRs #2 and #3 concerned browser assertions and exposed the local Python command.

## Limits

- The generator replay replaced the GitHub CLI process with deterministic response fixtures and supplied one synthetic team member. It read the saved cache and imported the emitted TypeScript with Node 24.22.3. It did not contact GitHub or render a gallery page.
- The scratch merge demonstrates the scoped-refresh repair for two unchanged included projects. Changed, excluded, deduplicated and older-cache records were outside that repair control.

## Tooling observation

Trace the fields in a property test’s provider fixture into the production dispatcher. Fifty generated package cases exercised the legacy fetchers because each stubbed repo row omitted the default branch supplied by the real listing. One two-manifest tree distinguished the production search from a first-candidate shortcut.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [CLAUDE.md](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/CLAUDE.md) | `5713191a97a48d873be01f4d986d20b075122142` |
| [README.md](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/README.md) | `b673177d096c0ea91400d9e0386f416c264297db` |
| [docs/LESSONS_LEARNED.md](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/docs/LESSONS_LEARNED.md) | `61b846ecdfe0b4e8ecf718ab09ac342b1cc6febe` |
| [package.json](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/package.json) | `d20c9140c9eba7968bf8e958861f7d6e49e257b3` |
| [playwright.config.ts](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/playwright.config.ts) | `7183fd05661e2f754e9ed520ae32a6467282252f` |
| [scripts/build_team_architectures.py](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py) | `c4015cb241771b58cda5d96da732363365acd0d8` |
| [scripts/build_user_architectures.py](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_user_architectures.py) | `7d401c856060135a43cf22c2b9d958d5323e56a2` |
| [specs/embeds.md](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/specs/embeds.md) | `08e68b11656a9d6f53c561fe7242b4396898867a` |
| [src/index.ts](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/src/index.ts) | `d4c28e3e9ed46ce03cea36a0c169dee887626060` |
| [tests/test_build_team_architectures.py](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py) | `9b97af117b0f3ead6264ce0519e07930f3a42d20` |
| [vitest.config.ts](https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/vitest.config.ts) | `7a5fe29b3b0f2a0c75bc6a7cb27f8f9833d39b57` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [alternate-pinned.txt](../evidence/embed.oshineye.dev/alternate-pinned.txt) | `fb29a118db4ee4207f41a7b72f761b381790a73029eb84174a6f059f0dab42e5` |
| [audit.py](../evidence/embed.oshineye.dev/audit.py) | `1c5c4eb8800ff22917868b5cb68c12c7aa1a4dff5178c6a622eb6f41f419481f` |
| [filtered-pinned.txt](../evidence/embed.oshineye.dev/filtered-pinned.txt) | `24faaf8b12357b180a70dc8aa6c601f0152f415b5277c1aa7278b92b1c6878d9` |
| [filtered-restore-siblings.txt](../evidence/embed.oshineye.dev/filtered-restore-siblings.txt) | `c73399b1cee2c783961d6eae7ef804ece0571371d251db180261dc2275bfa138` |
| [full-first-manifest.txt](../evidence/embed.oshineye.dev/full-first-manifest.txt) | `0eee02821ae74a1b13edda98a11a9dbcc9877b55d2d1ba237f5487f410743b79` |
| [full-pinned.txt](../evidence/embed.oshineye.dev/full-pinned.txt) | `fb29a118db4ee4207f41a7b72f761b381790a73029eb84174a6f059f0dab42e5` |
| [native-first-manifest.txt](../evidence/embed.oshineye.dev/native-first-manifest.txt) | `ae4757df0039624a92e938db1ed87d8611876dd43da372d53e9437ba032c624a` |
| [native-pinned.txt](../evidence/embed.oshineye.dev/native-pinned.txt) | `c2c0526dfec8f3b11099f33e61d3d3d0c65ca3be5582985328a9a7ca72c84934` |
| [receipts.json](../evidence/embed.oshineye.dev/receipts.json) | `42ce0d7202dadaf876f9c7f9aabfb3bd4d650e974091edf2dbfb3f096d84f36a` |
| [verified-blobs.jsonl](../evidence/embed.oshineye.dev/verified-blobs.jsonl) | `3dbeb1ec5aec93e58a69c5a4e83f87552e139cf0f332cc674689d4cef2ddbe7a` |

The GitHub snapshot returned no check-run records for the frozen commit.
