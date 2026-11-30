# adewale/rogue_planet

The CLI round-trip test passed after importing zero of three subscriptions because it read back the exporter's populated SQLite database. A second gap lets exports lose every supplied website URL while all 21 OPML package tests and six OPML command tests pass. The clean exporter preserves the link, and the clean importer writes all three subscriptions to a fresh destination.

Frozen default branch `main` at [`569d25dc60e0`](https://github.com/adewale/rogue_planet/tree/569d25dc60e0b5bcdcb17a816b44e4185df2542e).

## Reviewed scope

The frozen tree contains 150 blobs and 29 Go test files. Selected the OPML interchange boundary because an export must carry the feed reader's data and a destination must reconstruct subscriptions. Inspected the package and command fixtures, both CLI handlers, test-directory setup, config-to-SQLite path and relevant specification sections. Executed all 21 top-level tests in pkg/opml and the six TestOPML command tests, plus independent controls. Remaining packages and release tiers were outside the local sample.

**OPML package and wire format** — go test -mod=readonly -count=1 -v ./pkg/opml. On pushes and PRs to main, .github/workflows/go.yml:60 selects this package in go test -v -race -coverprofile=coverage.out -covermode=atomic ./...

Unmodified local package passed on Linux with Go 1.27.4. The exact-SHA November 5 Go CI run 42043193454 succeeded on Linux, macOS and Windows with Go 1.26.10 and was the latest main Go CI run in the snapshot. Later Dependabot runs are separate.

**OPML command integration with SQLite** — go test -mod=readonly -count=1 -v -run '^TestOPML' ./cmd/rp. The same three-OS Go CI job includes the command package.

Six selected command tests passed locally on the pinned source. Hosted receipts are job-level success for the same SHA. Local controls used temporary SQLite files, the pinned module checksums and offline dependency caches.

## Findings and retained proof

### The CLI round-trip test reads the source database as its import destination

The three exported subscriptions should appear in an initially empty destination after import.

cmd/rp/test_helpers.go:13 changes into the first temporary directory. cmd/rp/opml_integration_test.go:78 only places the second config elsewhere. Both configurations declare ./data/planet.db at cmd/rp/cmd_init.go:40 and cmd/rp/cmd_helpers.go:49 opens that relative path. Surfacing the existing command buffer showed 0 added and 3 duplicates on a passing clean test. Forcing nonempty imports into preview at cmd/rp/cmd_import_opml.go:32 still passed TestOPMLRoundTrip. TestOPMLImportRealWorldFile and TestOPMLImportDuplicateDetection failed in the same run. Changing into the destination directory produced 3/3 added on clean code and three missing-URL failures under the identical preview fault.

Expected behavior comes from cmd/rp/opml_integration_test.go:77 explicitly calls for a new database, and cmd/rp/opml_integration_test.go:113 checks the three original feed URLs after import. README.md:116 documents the user-facing import and export commands.

Give the destination its own SQLite file, establish it is empty before import and retain the three feed URL readbacks. Keep the two sibling command checks for their independent fixtures.

History comparison — unmatched in reviewed history. November 26 rogue_planet-01 through -03 cover conditional retries, legacy dates and discovery-time upserts. The November 29 failed-render and partial-write sections cover other owners. Neither review selected the two OPML database paths.

Evidence classification — witnessed, missed fault.

[cmd/rp/opml_integration_test.go L77](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/opml_integration_test.go#L77) [cmd/rp/opml_integration_test.go L113](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/opml_integration_test.go#L113) [cmd/rp/opml_integration_test.go L78](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/opml_integration_test.go#L78) [cmd/rp/cmd_import_opml.go L32](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_import_opml.go#L32) [cmd/rp/test_helpers.go L13](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/test_helpers.go#L13) [cmd/rp/cmd_helpers.go L49](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_helpers.go#L49) [cmd/rp/cmd_init.go L40](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_init.go#L40) [README.md L116](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/README.md#L116)

### Dropping supplied website URLs from exported OPML escapes both sampled tiers

A feed's supplied human-readable website is emitted as htmlUrl while xmlUrl still identifies the subscription.

pkg/opml/opml_test.go:235 supplies a website, but TestRoundTrip at pkg/opml/opml_test.go:270 compares only feed URL and title. Removing the outbound assignment at pkg/opml/opml.go:147 kept all 21 package and six command tests green. A separate standard XML reader found the Harbor feed URL intact and its website absent, and exited 1. It accepted the clean exporter and the same attributes in a different order, which specs/opml-research.md:588 permits.

Expected behavior comes from specs/opml-research.md:133 gives distinct literal feed and website URLs, and specs/opml-research.md:147 defines htmlUrl. cmd/rp/cmd_export_opml.go:40 supplies both from the persisted feed. The website is optional.

Check the serialized htmlUrl and xmlUrl against independent, different literals for a known feed and ensure a feed with no known homepage gains none. Keep XML attribute order unconstrained.

History comparison — related mechanism. November 26 rogue_planet-03 showed a stored discovery field could regress while checks of other upsert results stayed green. This observation concerns a different field and owner, the outgoing OPML XML document.

Evidence classification — witnessed, missed fault.

[cmd/rp/cmd_export_opml.go L40](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_export_opml.go#L40) [specs/opml-research.md L133](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/specs/opml-research.md#L133) [specs/opml-research.md L147](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/specs/opml-research.md#L147) [specs/opml-research.md L588](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/specs/opml-research.md#L588) [pkg/opml/opml_test.go L235](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml_test.go#L235) [pkg/opml/opml_test.go L270](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml_test.go#L270) [pkg/opml/opml.go L147](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml.go#L147)

### The import parser independently recognizes a supplied website URL

Extracting a literal OPML outline preserves its website separately from the feed URL.

Dropping the incoming WebURL assignment at pkg/opml/opml.go:114 failed TestExtractFeeds_HTMLUrl at pkg/opml/opml_test.go:541 with the expected website and an empty actual value. The independent writer check still passed. Reordering the XML attributes left both the package and writer checks green.

Expected behavior comes from pkg/opml/opml_test.go:526 supplies XML written by the test with different feed and website addresses.

Retain the literal incoming fixture alongside the outbound check. Each catches a loss the other direction accepts.

History comparison — no finding. The November 26 coverage limitations explicitly excluded an independent OPML audit.

Evidence classification — retained, positive control.

[pkg/opml/opml_test.go L526](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml_test.go#L526) [pkg/opml/opml_test.go L541](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml_test.go#L541) [pkg/opml/opml.go L114](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml.go#L114)

## Executed checks

**Baseline** — Exit 0, all 21 top-level package tests passed.

```text
go test -mod=readonly -count=1 -v ./pkg/opml, frozen copy in replay.py
```

**Baseline** — Exit 0, all six selected CLI tests passed using real SQLite.

```text
go test -mod=readonly -count=1 -v -run '^TestOPML' ./cmd/rp, frozen copy in replay_cli.py
```

**Control** — Exit 0, 0/3 imported, all three skipped as existing.

```text
go test -mod=readonly -count=1 -v -run '^TestOPMLRoundTrip$' ./cmd/rp, replay_cli.py trace variant prints the existing import buffer
```

**Fault** — Exit 1 overall. The round-trip passed while every nonempty import took the read-only preview route. RealWorldFile and DuplicateDetection failed.

```text
go test -mod=readonly -count=1 -v -run '^TestOPML' ./cmd/rp, replay_cli.py preview variant
```

**Control** — Exit 0. With its own destination working directory the import added all three feeds and the URL readbacks passed.

```text
go test -mod=readonly -count=1 -v -run '^TestOPMLRoundTrip$' ./cmd/rp, replay_cli.py isolated variant
```

**Fault** — Exit 1. All three expected feed URLs were absent under the identical preview fault.

```text
go test -mod=readonly -count=1 -v -run '^TestOPMLRoundTrip$' ./cmd/rp, replay_cli.py isolated-preview variant
```

**Control** — Exit 0. Harbor had its literal homepage and Inland had no homepage.

```text
go test -mod=readonly -count=1 -v ./wirecheck, independent reader in replay.py baseline variant
```

**Fault** — Exit 0, all 21 package tests passed.

```text
go test -mod=readonly -count=1 -v ./pkg/opml, replay.py drop-export variant removes the website assignment
```

**Fault** — Exit 0, all six CLI tests passed the same outbound omission.

```text
go test -mod=readonly -count=1 -v -run '^TestOPML' ./cmd/rp, replay_cli.py drop-export variant
```

**Fault** — Exit 1, Harbor website was absent while both feed URLs remained correct.

```text
go test -mod=readonly -count=1 -v ./wirecheck, replay.py drop-export variant
```

**Allowed** — Both exited 0 after swapping the declarations that determine outgoing XML attribute order. See also reorder-stock.log.

```text
go test -mod=readonly -count=1 -v ./pkg/opml and go test -mod=readonly -count=1 -v ./wirecheck, replay.py reorder variant
```

**Fault** — Package exit 1 at TestExtractFeeds_HTMLUrl. The writer reader exited 0 in drop-import-wire.log.

```text
go test -mod=readonly -count=1 -v ./pkg/opml and go test -mod=readonly -count=1 -v ./wirecheck, replay.py drop-import variant
```

## Invariant owner and independent checks

The test constructs both installations and can assign distinct absolute database paths, making aliasing impossible. Keep the independent destination readback. GenerateWithTimeProvider is the single owner of the Feed-to-Outline mapping at pkg/opml/opml.go:132. Its two named URL fields express separate roles. The external XML names and the reader that consumes them still warrant independent boundary checks.

## Proposed pull requests

### Extend · Isolate the destination database in the OPML command round-trip

The command fixture owns both environments. The clean import should add three subscriptions to an empty destination and the preview-only import should leave all three absent.

Verified PR #11 changes command signatures and this exact test. Its frozen c2376db head still uses dir2 := t.TempDir() at line 78 and retains the same URL readback. Append the fixture correction there. Verified #9 does not change the command integration test.

### Create · Assert homepage URLs in serialized OPML exports

Add a focused pkg/opml test of the two wire attributes using distinct values, and keep acceptance of reordered attributes. The existing inbound fixture covers extraction separately.

Neither verified #11 nor #9 changes pkg/opml/opml_test.go. #11 refactors extraction. The added OPML tests in #9 exercise input parsing and size limits. #15, #16 and #20 concern CI or dependency configuration.

## Limits

- Local trials exercised the two selected Go tiers on Linux without the hosted race or coverage flags. CLI tests invoked the command handlers directly. The native argument dispatcher, live publishers, parser fuzzing and other packages were outside the sample.
- The homepage result concerns the generated export document. The audit makes no claim that importing OPML into SQLite must persist optional website metadata.

## Tooling observation

A separate config directory can still select the same relative SQLite file. Logging the command's existing result exposed a 0/3 import behind a green identity readback. Repeating the same preview-only fault with an empty destination distinguished the faulty fixture from the healthy sibling checks.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/go.yml](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/.github/workflows/go.yml) | `d2fddeae6ff0ace037cce3be51d1ccec73435200` |
| [CLAUDE.md](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/CLAUDE.md) | `efa1d5e809968f5bb21209123038ba674e2adb87` |
| [README.md](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/README.md) | `319d03e90319629db02b85490becf19dcf6510fb` |
| [TESTING.md](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/TESTING.md) | `5036e68684948e54a7d4953aafad48a63882d725` |
| [go.mod](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/go.mod) | `e73fbf261417da36b8dd06d42140b9722914f2f6` |
| [specs/opml-research.md](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/specs/opml-research.md) | `a581af8baf475373597993d63c479ef56422fb2b` |
| [pkg/opml/opml.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml.go) | `25ff0bdd5c451edfa452bf3aefff55de4bed786f` |
| [pkg/opml/opml_test.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/opml/opml_test.go) | `7daf6ecc3934272fdc3d24438b32eeca811262dd` |
| [pkg/timeprovider/timeprovider.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/timeprovider/timeprovider.go) | `147233d39369c9ee9239c85146510768345079bd` |
| [cmd/rp/opml_integration_test.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/opml_integration_test.go) | `d7e2e3648155d8a28626433b8ab892a145043221` |
| [cmd/rp/test_helpers.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/test_helpers.go) | `a5b205773c47f854c50a8c7e768e96517f455d2d` |
| [cmd/rp/cmd_export_opml.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_export_opml.go) | `b0ea4740199ebc38184d1aedba69c385d66dd529` |
| [cmd/rp/cmd_import_opml.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_import_opml.go) | `3115e8b1ccc7fe8a5e1a69ccfe120e377df9b540` |
| [cmd/rp/cmd_add_feed.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_add_feed.go) | `462deac9aefaa75fd95d663e4d1519e49e5ff6e3` |
| [cmd/rp/cmd_init.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_init.go) | `3483eff35f88e1c56e0245389f3879b312afad88` |
| [cmd/rp/cmd_list_feeds.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_list_feeds.go) | `7eb4bb88cd0ad6f9eb0ac98b40b29357664c3dfa` |
| [cmd/rp/cmd_helpers.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/cmd/rp/cmd_helpers.go) | `d8d013fc73b9dcd5ce09110489184f83c6144434` |
| [pkg/config/config.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/config/config.go) | `9fb8db7dae9806da3d8d34536c960258f424920a` |
| [pkg/repository/repository.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/repository/repository.go) | `fbca4b60597fa27e9ef7c8607cc11cc1489c2abc` |
| [pkg/crawler/crawler.go](https://github.com/adewale/rogue_planet/blob/569d25dc60e0b5bcdcb17a816b44e4185df2542e/pkg/crawler/crawler.go) | `955fa2e2fee7ed3302c4065179682ea9b91f8878` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [baseline-stock.log](../evidence/rogue_planet/baseline-stock.log) | `f0be6b5d2ffe5e54ace9be643d06c5ab4ae3643c2c0e7cdf4d9e3face621ed49` |
| [baseline-wire.log](../evidence/rogue_planet/baseline-wire.log) | `0b74769e16313ab77fb5dc06b6a705f1efc8e17ec0e1b49276d7529680f8af1c` |
| [cli-baseline.log](../evidence/rogue_planet/cli-baseline.log) | `cad894819344f8bbf7ab4749dbbeff98acd33fbe9b1cf0864a40e5a915bfad8f` |
| [cli-drop-export.log](../evidence/rogue_planet/cli-drop-export.log) | `4d67cd621b51043faf7c0f16585dd313c2975031a8f236ac4fcec99e5b9083bb` |
| [cli-isolated-preview.log](../evidence/rogue_planet/cli-isolated-preview.log) | `18c1e8d59c9d15024d06653ece588d7ef23a159bacf9bbdd73c089d61f7658f3` |
| [cli-isolated.log](../evidence/rogue_planet/cli-isolated.log) | `89cb4d1a6ffb76c0f686e39e138015df7a6ff0d6d06cabe71d596148700587f6` |
| [cli-preview.log](../evidence/rogue_planet/cli-preview.log) | `9e11f074c8acd7492b03c92cf251452f62ca2c25ff9063abc6cbce0d3b069bb3` |
| [cli-trace.log](../evidence/rogue_planet/cli-trace.log) | `7db7de140eb40444e7d4518f6b726efedfffea0b40e6f40cf5c2ca23df1cb4b1` |
| [drop-export-stock.log](../evidence/rogue_planet/drop-export-stock.log) | `36d9b6ca1b3317e34e984eb2207b056dfd7a3ff2ffd29cf3e2786d4281c4a50f` |
| [drop-export-wire.log](../evidence/rogue_planet/drop-export-wire.log) | `ffe658cf46a5da32d62d0724e2e61e7a67b79d11c76e18ba738f0e79a771745e` |
| [drop-import-stock.log](../evidence/rogue_planet/drop-import-stock.log) | `afde324ba9afa87fd8cb289cc56888681b576252b695390eff0b15b0cd376682` |
| [drop-import-wire.log](../evidence/rogue_planet/drop-import-wire.log) | `8ae0e8fa61b972b93fced94eb2d696dd12d0303510b4b22304aa6b4c21204cc4` |
| [reorder-stock.log](../evidence/rogue_planet/reorder-stock.log) | `a007e524350a59ef7eb25d7a7228d237794ed096257e56bd2dd90fac458f68e2` |
| [reorder-wire.log](../evidence/rogue_planet/reorder-wire.log) | `4cc7137102b1dfee3433b265e5008d95ed556f4613683263e8311d598d9344be` |
| [replay.py](../evidence/rogue_planet/replay.py) | `6c2d73f46787e8080ba98c768662d5c11170b9d8e07c468603c83f677c481b75` |
| [replay_cli.py](../evidence/rogue_planet/replay_cli.py) | `85651ada686db6a620ac883dfc671be9cda0cbcb046da457a1efb3bb46aa28db` |
| [website_wire_test.go](../evidence/rogue_planet/website_wire_test.go) | `fd73e2c9af9daeee0911727d0e8bc6baaa50e6c1ef13c4fa848aee3af7d85fef` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-go, actions/cache, codecov/codecov-action, actions/upload-artifact, golangci/golangci-lint-action, securego/gosec, aquasecurity/trivy-action, github/codeql-action/upload-sarif - Update #1731544740](https://github.com/adewale/rogue_planet/actions/runs/45738857112) | dynamic | success |
| [github_actions in /. - Update #1731544641](https://github.com/adewale/rogue_planet/actions/runs/45738853715) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-go, actions/cache, codecov/codecov-action, actions/upload-artifact, golangci/golangci-lint-action, securego/gosec, aquasecurity/trivy-action, github/codeql-action/upload-sarif - Update #1715547209](https://github.com/adewale/rogue_planet/actions/runs/44440382070) | dynamic | success |
| [github_actions in /. - Update #1715547121](https://github.com/adewale/rogue_planet/actions/runs/44440378588) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-go, actions/cache, codecov/codecov-action, actions/upload-artifact, golangci/golangci-lint-action, aquasecurity/trivy-action, github/codeql-action/upload-sarif - Update #1697225655](https://github.com/adewale/rogue_planet/actions/runs/43137690713) | dynamic | success |
| [github_actions in /. - Update #1697225574](https://github.com/adewale/rogue_planet/actions/runs/43137686344) | dynamic | success |
| [github_actions in /. - Update #1683291703](https://github.com/adewale/rogue_planet/actions/runs/42043211799) | dynamic | success |
| [github_actions in /. - Update #1683291664](https://github.com/adewale/rogue_planet/actions/runs/42043211242) | dynamic | success |
| [Action pinning](https://github.com/adewale/rogue_planet/actions/runs/42043193975) | push | success |
| [Go CI](https://github.com/adewale/rogue_planet/actions/runs/42043193454) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#20 Build(deps): Bump the github-actions group across 1 directory with 9 updates](https://github.com/adewale/rogue_planet/pull/20) | 1 |
| [#16 ci: remove duplicate Go caching and stale PR work](https://github.com/adewale/rogue_planet/pull/16) | 1 |
| [#15 Use setup-go caching without a second overlapping cache](https://github.com/adewale/rogue_planet/pull/15) | 1 |
| [#9 Add comprehensive security and quality audit report](https://github.com/adewale/rogue_planet/pull/9) | 44 |
| [#11 Refactor: Pass context to all command functions and improve error handling](https://github.com/adewale/rogue_planet/pull/11) | 34 |
