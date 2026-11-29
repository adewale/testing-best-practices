# Team architecture refreshes can remove eligible projects from the registry

**Repository** `adewale/embed.oshineye.dev`, revision `46afa2315151797b97d5c349cb2a5da17beea820` on `main`.

**Scope.** The Python team-architecture builder reads repository manifests, saves per-repository snapshots and generates the registry used by the team gallery. Two ordinary build sequences removed an eligible project from both the saved project list and the generated TypeScript. The grid constructs a card for each entry and the detail route checks membership in that list. [README.md:68–77][readme] · [src/index.ts:82–103][grid] · [src/index.ts:435–445][detail]

## Refresh state and ownership

| Transition | Owner and expected state | Source |
| --- | --- | --- |
| Start discovery | A scoped refresh selects the repositories to recalculate. The command promises that the others stay on cache. | [scripts/build_team_architectures.py:487–508][flags] |
| Inspect a repository | A completed inclusion or exclusion can be reused for the same tree and analysis version. A required blob that could not be read leaves the new result undecided. | [scripts/build_team_architectures.py:791–825][reuse] · [scripts/build_team_architectures.py:828–863][decision] |
| Publish and reload | The builder persists both the user-wide list and per-repo snapshots. The next ordinary build reads the saved list and emits its projects into the registry. | [scripts/build_team_architectures.py:1477–1516][reload] · [scripts/build_team_architectures.py:1529–1559][publish] |

### Witnessed — A one-repository refresh removes its untouched sibling

A full refresh published two qualifying projects, `harbor` and `orchard`. Running `--refresh --repos fixture-user/orchard` with both trees unchanged produced just `orchard`. The disk cache still marked **both** snapshots included, but its project list and the generated registry omitted `harbor`, and `totalFound` fell from 2 to 1. The next ordinary build repeated the omission. An unfiltered refresh restored both projects without reading any blobs.

The discovery loop copies untouched snapshots and skips appending their projects. The writer saves the selected subset as the complete result for the user. Apply selected replacements to the previous complete inventory, preserving untouched records, including those held only in an older cache's project list. Derive deduplication, ranking, totals and output from that merged inventory. [scripts/build_team_architectures.py:1252–1295][select] · [scripts/build_team_architectures.py:1305–1319][count] · [scripts/build_team_architectures.py:1529–1559][publish]

### Witnessed — An unavailable manifest becomes a reusable exclusion

Starting with both projects present, the fixture advanced `orchard` to a new tree. Its manifest still declared the same qualifying dependency. All five reads of that blob returned HTTP 503. The build returned normally, saved the new tree as `included: false`, and published only `harbor`. On the next ordinary `--refresh` the same manifest was available. The builder made **zero** blob reads and again omitted `orchard`. A forced refresh read the blob once and restored the project at the same tree SHA.

After the last 503, the CLI adapter returns an empty string. Blob selection converts that into missing content and the analyzer saves an exclusion. The unchanged-tree check then accepts the stored result. Give discovery a retryable incomplete outcome when the tree identifies a relevant blob whose content is unavailable. Keep the last completed result and commit a new tree/version as reusable only once the reads needed for its verdict succeed. Successful exclusions and blob-SHA checks still support cheap refreshes. [scripts/build_team_architectures.py:368–400][retries] · [scripts/build_team_architectures.py:703–710][blob] · [scripts/build_team_architectures.py:748–771][manifest] · [scripts/build_team_architectures.py:800–811][reuse] · [scripts/build_team_architectures.py:837–858][decision]

## Local evidence

From the audit directory, `python -B evidence/public/embed.oshineye.dev/refresh.py sources/embed.oshineye.dev` invoked the pinned `main()` seven times. It intercepted the GitHub CLI process with synthetic responses, suppressed retry sleeps, supplied one synthetic team member, and redirected the builder's output to a temporary directory. The replay read the real JSON and generated TypeScript from disk. Both contract checks failed with exit 1. The initial full build, unfiltered refresh and forced recovery passed their controls. [Replay](../../evidence/public/embed.oshineye.dev/refresh.py) · [Seven observations](../../evidence/public/embed.oshineye.dev/observed.txt)

From the pinned source directory, `python -B -m unittest discover -s tests -p test_build_team_architectures.py` passed all 10 repository tests. Those checks cover filter parsing, cache reuse and a raised rate-limit error. The reproduction ends at generated registry data. Rendering, deployment, and live GitHub behavior were outside the execution. [tests/test_build_team_architectures.py:176–289][tests]

[readme]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/README.md#L68-L77
[grid]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/src/index.ts#L82-L103
[detail]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/src/index.ts#L435-L445
[flags]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L487-L508
[reuse]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L791-L825
[decision]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L828-L863
[reload]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L1477-L1516
[publish]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L1529-L1559
[select]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L1252-L1295
[count]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L1305-L1319
[retries]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L368-L400
[blob]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L703-L710
[manifest]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/scripts/build_team_architectures.py#L748-L771
[tests]: https://github.com/adewale/embed.oshineye.dev/blob/46afa2315151797b97d5c349cb2a5da17beea820/tests/test_build_team_architectures.py#L176-L289

<!-- audit-record
{"revision":"46afa2315151797b97d5c349cb2a5da17beea820","read":["README.md","package.json","src/index.ts","src/embeds/registry.ts","src/embeds/v1/cloudflare-architecture-viz/mermaid.ts","src/embeds/v1/cloudflare-architecture-viz/index.html","src/embeds/v1/avatar-stack/index.html","src/presence/room.ts","specs/embeds.md","scripts/build_team_architectures.py","scripts/build_user_architectures.py","tests/test_build_team_architectures.py","tests/e2e/avatar-stack-presence.spec.ts","tests/e2e/embed-behaviour.spec.ts"],"executions":["python -B evidence/public/embed.oshineye.dev/refresh.py sources/embed.oshineye.dev (seven calls to production main, contract exit 1)","python -B -m unittest discover -s tests -p test_build_team_architectures.py (10 passed)"],"findings":[{"class":"witnessed","title":"A one-repository refresh removes its untouched sibling from the generated registry"},{"class":"witnessed","title":"An unavailable manifest becomes a reusable exclusion after the service recovers"}]}
-->
