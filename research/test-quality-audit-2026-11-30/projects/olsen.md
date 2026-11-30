# adewale/olsen

Olsen's passing orientation and CLI tests miss visible failures in thumbnails. Indexing ten EXIF-tagged JPEGs exchanged the pixel layouts for orientations 5 and 8 and left a small orientation-6 photo sideways. Exporting a separately verified 256px thumbnail failed because the CLI queried a nonexistent column. A scratch repair passed the same cases, including the exact stored-byte export.

Frozen default branch `main` at [`0697b81deca8`](https://github.com/adewale/olsen/tree/0697b81deca8c35ea822a7d31400bf2989c56f16).

## Reviewed scope

The frozen tree has 242 blobs and 52 Go test files. Followed two contracts from the CLI through the indexer, real quality pipeline and SQLite catalog: displayed pixel orientation and extraction of a selected thumbnail. Inspected the quality and CLI assertions, model tests, relevant database paths and CI routing. Locally ran the full quality and model packages and the selected CLI test. RAW decoding, browser rendering and other query/indexer contracts were outside this sample.

**Go unit and CLI tests** — .github/workflows/ci.yml:50 invokes make test-ci on main pushes and PRs targeting main. Makefile:97 runs all packages, then runs the short suite with -race. cmd/olsen/cli_integration_test.go:40 builds the real CLI.

The default-branch CI push was at the frozen SHA. Test job 127279530545, run 42037553605, succeeded November 5. Offline Go 1.27.4 ran all ten quality tests, both model tests and TestThumbnailCommand_Exists successfully.

**Catalog and binary smoke** — .github/workflows/ci.yml:67 indexes four photos and checks verify and stats. The local replay indexed ten real tagged JPEGs, read the saved SQLite rows and invoked olsen thumbnail.

Hosted smoke belongs to the same successful Test job. The local unmodified binary indexed all ten photos, then failed to export an existing row. Its stored bytes were still available for the independent orientation check.

**Scheduled mutation job** — .github/workflows/mutation.yml:26 calls make test-mutation. Makefile:213 and Makefile:216 select database and query.

Scheduled job 137883966710 succeeded at the frozen SHA on November 23. Its package selection excludes the orientation and CLI implementations. No local campaign run.

## Findings and retained proof

### EXIF orientations 5 and 8 exchange a transpose and a counterclockwise rotation

A correctly oriented thumbnail puts each source landmark in its EXIF display position.

internal/quality/quality_test.go:24 checks only applied and width/height, includes tag 8 and omits tag 5. On 384×256 input, both produced 43×64 stored thumbnails. Tag 5 gave CF/BE/AD instead of AD/BE/CF, and tag 8 gave AD/BE/CF instead of CF/BE/AD. internal/quality/orientation.go:55 and internal/quality/orientation.go:82 exchange those maps. All six other tags matched. On the repaired baseline, substituting a transpose for tag 6 still passed the entire quality package while the independent pixel check failed.

Expected behavior comes from internal/quality/orientation.go:7 commits to EXIF values 1–8. The project's orientation specification describes pixel-level transforms and correction before resizing at docs/archive/completed/THUMBNAIL_QUALITY_IMPLEMENTATION_STATUS.md:35 and :81. Pillow 13.0.0 independently applied EXIF tag 274 to each real source JPEG. Six distinguishable gray blocks made the resulting grid readable without exact JPEG colors.

Correct both coordinate assignments. Extend the orientation table with an asymmetric labeled image and independently specified layouts for all eight tags. Preserve dimensions, no-op/invalid tag behavior and tracker checks.

History comparison — unmatched in reviewed history. November 26 olsen-03 assessed RAW binding execution and the actual format of its fixtures. November 29's Olsen Timeline report covered unknown-year URL and facet handling. Neither exercised EXIF pixel placement.

Evidence classification — witnessed, product behavior.

[docs/archive/completed/THUMBNAIL_QUALITY_IMPLEMENTATION_STATUS.md L35](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/docs/archive/completed/THUMBNAIL_QUALITY_IMPLEMENTATION_STATUS.md#L35) [internal/quality/quality_test.go L24](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/quality_test.go#L24) [internal/quality/orientation.go L7](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/orientation.go#L7) [internal/quality/orientation.go L55](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/orientation.go#L55) [internal/quality/orientation.go L82](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/orientation.go#L82)

### The below-64px fallback stores the original orientation

The tiny stored preview of a smaller photo stays at its natural size and displays with its EXIF orientation applied.

A 384×256 tag-6 image showed the expected DA/EB/FC. A 48×32 tag-6 image stored ABC/DEF in 48×32. The ordinary unrotated 48×32 image retained its correct size and layout. internal/quality/pipeline.go:104 rebinds the oriented image inside the pipeline, then internal/indexer/indexer.go:548 encodes the caller's original image on fallback. TestGenerateThumbnailsSkipsUpscaling uses 200×100, which still produces a regular 64px output (internal/quality/quality_test.go:136). The scratch fallback correction passed both small controls.

Expected behavior comes from internal/quality/pipeline.go:98 corrects orientation before size selection. The indexer explicitly supplies the original-size tiny thumbnail when no configured size fits at internal/indexer/indexer.go:542. The independent EXIF decoder and source dimensions give a 32×48 portrait for the 48×32 tag-6 input.

Use the oriented pixels once for both resized and native-size thumbnail generation. Exercise the indexer with a small non-square tagged image, decode the stored tiny BLOB and keep the existing no-upscaling check.

History comparison — unmatched in reviewed history. November 26 olsen-01/02 cover transactional preservation of stored rows; November 26 olsen-03 separates decoder fixtures and execution. None checks which image is encoded when no size tier fits. The November 29 Timeline findings cover another owner.

Evidence classification — witnessed, product behavior.

[internal/quality/quality_test.go L136](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/quality_test.go#L136) [internal/quality/pipeline.go L98](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/pipeline.go#L98) [internal/quality/pipeline.go L104](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/pipeline.go#L104) [internal/indexer/indexer.go L542](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/indexer/indexer.go#L542) [internal/indexer/indexer.go L548](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/indexer/indexer.go#L548)

### The thumbnail CLI cannot export a thumbnail that is present in the catalog

The documented thumbnail command writes the selected photo and size's existing JPEG BLOB to the caller's output path.

cmd/olsen/cli_integration_test.go:230 runs only thumbnail --help, ignores its exit code and checks two diagnostic substrings. It passed while the real command exited 1 with 'no such column: thumbnail_data' and created no file. internal/database/schema.go:75 defines data and internal/database/database.go:153 writes it. cmd/olsen/commands.go:361 selects thumbnail_data. Replacing just that projection on the export path returned exactly the existing 2,362 bytes. With a different JPEG encoding and CLI flag order the repaired command returned the correspondingly different 2,350 bytes.

Expected behavior comes from specs/olsen_specs.md:1451 describes selecting data by photo and size and specs/olsen_specs.md:1463 describes writing that data to file. The current supported numeric sizes are declared at cmd/olsen/main.go:230. The replay queried the actual catalog independently for the specified photo's 256px BLOB.

Repair the exact-size lookup and extend the built-binary test to export an indexed photo into a fresh directory. Compare the output to the requested catalog row. Keep the CLI's size parsing and the explorer's separate smaller-size fallback semantics.

History comparison — related mechanism. November 27 PDA's exported-attachment replay (November 26 pda-02; replay control d3dfc73ed6d4ddba) demonstrated that surface assertions can miss absent or incorrect export bytes. Olsen's failing operation is a SQLite projection behind a help-only test. November 26 olsen-01 through olsen-04 and the November 29 Timeline report cover different mechanisms.

Evidence classification — witnessed, product behavior.

[cmd/olsen/cli_integration_test.go L230](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/cli_integration_test.go#L230) [internal/database/database.go L153](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/database/database.go#L153) [internal/database/schema.go L75](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/database/schema.go#L75) [cmd/olsen/commands.go L361](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/commands.go#L361) [specs/olsen_specs.md L1451](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/specs/olsen_specs.md#L1451) [specs/olsen_specs.md L1463](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/specs/olsen_specs.md#L1463) [cmd/olsen/main.go L230](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/main.go#L230)

### Keep size validation and fallback ordering as separate model contracts

The boundary accepts the four published sizes and rejects unsupported strings. An explorer fallback checks the requested size before successively smaller candidates.

pkg/models/types_test.go:11 supplies four literal input strings and pkg/models/types_test.go:27 explicitly rejects nine malformed/unsupported values. pkg/models/types_test.go:37 enumerates the fallback order for each size. Both native tests passed. These checks exercise parsing and order apart from reading a BLOB.

Expected behavior comes from cmd/olsen/main.go:230 lists the supported sizes. internal/explorer/repository.go:334 documents the smaller-size fallback.

Retain both tests and the independent SQLite/CLI extraction proof.

History comparison — no finding. Neither November 26's Olsen database/RAW/runner findings nor November 29's Timeline report proposed deleting these boundary tests.

Evidence classification — retained, positive control.

[internal/explorer/repository.go L334](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/explorer/repository.go#L334) [pkg/models/types_test.go L11](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/pkg/models/types_test.go#L11) [pkg/models/types_test.go L27](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/pkg/models/types_test.go#L27) [pkg/models/types_test.go L37](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/pkg/models/types_test.go#L37) [cmd/olsen/main.go L230](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/main.go#L230)

## Executed checks

**Baseline** — Native quality package, CLI test, Go build and index exited 0. The audit exited 1: tags 5 and 8 were exchanged, small tag 6 stayed sideways, and export exited 1 for an existing row. Six other standard orientations and the small unrotated photo matched independently.

```text
From the audit root: python3 evidence/public/olsen/replay.py sources/olsen pinned
```

**Control** — Exit 0. Only the two orientation maps, the pixels fed to the fallback encoder and the export SQL projection changed in the disposable copy. All ten stored images matched. The command wrote the requested 2,362 bytes.

```text
python3 evidence/public/olsen/replay.py sources/olsen repaired
```

**Fault** — Exit 1. Substituting a transpose for the repaired tag-6 rotation preserved dimensions. Both native test commands passed. Both tag-6 landmark checks failed; the separate export comparison still passed.

```text
python3 evidence/public/olsen/replay.py sources/olsen fault
```

**Allowed** — Exit 0. On the same repaired source, JPEG quality 72 instead of 96 and flags preceding the photo ID preserved all layouts and export. The stored and exported JPEG both measured 2,350 bytes.

```text
python3 evidence/public/olsen/replay.py sources/olsen allowed
```

**Baseline** — Exit 0: TestParseThumbnailSize and TestThumbnailSizeFallbackOrder both passed.

```text
From sources/olsen: GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOMODCACHE=/tmp/olsen-current-audit/gopath/pkg/mod GOCACHE=/tmp/test-audit-go-cache /tmp/test-audit-toolchain/go/bin/go test -mod=readonly ./pkg/models -count=1 -v
```

## Invariant owner and independent checks

Make the oriented image the single input to every thumbnail encoder, including the below-64px fallback. The image-stage owner can enforce one orientation application; independent landmark assertions still establish the correct EXIF maps. The database can own an exact-size lookup for the CLI, keeping column selection with the schema. The explorer can apply its own decreasing-size retry policy on that lookup. Retain tests for CLI parsing, exact stored bytes and the distinct explorer behavior.

## Proposed pull requests

### Create · Correct EXIF thumbnail orientation at regular and original sizes

The quality pipeline and indexer's native-size fallback serve the same displayed-thumbnail contract. Accept when all eight labeled orientations match, a below-64px tag-6 JPEG stays at its correctly rotated natural dimensions, and the no-upscale tests pass.

Verified open #16 changes action versions only in CI, mutation and Ruff workflows. #13 changes only Ruff workflow triggers. Neither covers quality, indexing or these tests.

### Create · Export the requested catalog thumbnail through the CLI

The CLI and database reader own exact-size extraction. Have the built binary export from a real catalog containing distinguishable photos and sizes. Require the destination bytes to match the selected row. Keep help discovery and the independent explorer fallback contract.

Verified #16 changes action versions in three workflows and #13 changes the Ruff trigger. Neither touches the CLI, SQLite lookup or CLI tests.

## Limits

- Ten generated JPEGs cover EXIF layout on stored 64px thumbnails and one export at 256px. This run did not exercise RAW libraries, real camera files, browser rendering, all export sizes or absent-row behavior.
- Hosted CI supplies the exact-revision broad result. Local execution used Go 1.27.4 and cached dependencies. Scratch runs disabled VCS stamping because the verified source snapshot has no repository metadata.

## Tooling observation

At different points in the same thumbnail flow the appropriate oracle changes. Gray-block centers tolerated ordinary JPEG encoding differences for orientation. Export needed exact equality with the matching database row. Watching only the CLI output would have hidden the indexer's independent image defects because the read failed first.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/.github/workflows/ci.yml) | `492a001634b3eff6d082b642b5da8371e3069047` |
| [.github/workflows/mutation.yml](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/.github/workflows/mutation.yml) | `c982a9a6513af71de7d472b7c02ee3274ba3fefc` |
| [CLAUDE.md](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/CLAUDE.md) | `2114353791b314f07c4c6d9bb85bc120de4c20a9` |
| [Makefile](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/Makefile) | `e0ef7516a89b64be8082a3aed20b035a734ca11c` |
| [go.mod](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/go.mod) | `5637c88f153897ef3f3e6ba340f8e17d55897b2e` |
| [cmd/olsen/cli_integration_test.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/cli_integration_test.go) | `1e5a3d3ced9f039e133f950ec12765fbe5a043e4` |
| [cmd/olsen/commands.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/commands.go) | `aba8590e98da964b05514a13f574ece41931ed99` |
| [cmd/olsen/doc_sync_test.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/doc_sync_test.go) | `0e966836f73388aeec85b2e63e011a09defd1d40` |
| [cmd/olsen/main.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/cmd/olsen/main.go) | `28c2a3778768aae441378dba3e1b7c6a2add2183` |
| [docs/archive/completed/THUMBNAIL_QUALITY_IMPLEMENTATION_STATUS.md](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/docs/archive/completed/THUMBNAIL_QUALITY_IMPLEMENTATION_STATUS.md) | `e73bfd7ba880b51693d347905ecbbcaea768643d` |
| [internal/database/database.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/database/database.go) | `0eb2eb7d0bb1822616d609d798f536724a2350fb` |
| [internal/database/schema.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/database/schema.go) | `a1ef5e5778c79201cc13330f33cc31bd956f7de3` |
| [internal/explorer/repository.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/explorer/repository.go) | `0be215e34b159ec994ab270f5e03a6e7c8f6d4a6` |
| [internal/indexer/indexer.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/indexer/indexer.go) | `9171b9721eacb39fc5ed308a552bf82877d58dc7` |
| [internal/indexer/metadata.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/indexer/metadata.go) | `ca50f0e6a04658a29c3837e7fa51e32e6b29df9a` |
| [internal/indexer/thumbnail.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/indexer/thumbnail.go) | `9e2d0d6291d83c6989b23dbea873aa50d2aef295` |
| [internal/indexer/thumbnail_test.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/indexer/thumbnail_test.go) | `2e385e7f9718f83cad26b0293b5e0cb8258766b1` |
| [internal/quality/orientation.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/orientation.go) | `b8bd35b622b2ca1a556f5e5f791f633953fdc4cd` |
| [internal/quality/pipeline.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/pipeline.go) | `09e3c89421491650c9d7a13a0093b36addeb3b20` |
| [internal/quality/quality_test.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/quality_test.go) | `1dab7cfb2ee909180d6038410daa3b619a66a1c1` |
| [internal/quality/resize_differential_test.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/internal/quality/resize_differential_test.go) | `953eae897245a8a19871fa44207b06d2127260b7` |
| [pkg/models/types.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/pkg/models/types.go) | `331793dbc54b26e27f32c22275f662b601c847e2` |
| [pkg/models/types_test.go](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/pkg/models/types_test.go) | `a62f96976d1dee2a1d93029b2779fa480c6caab7` |
| [specs/olsen_specs.md](https://github.com/adewale/olsen/blob/0697b81deca8c35ea822a7d31400bf2989c56f16/specs/olsen_specs.md) | `d75513f1e3cbca5d2ccad8d070cbab1c64d83d1f` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [allowed.log](../evidence/olsen/allowed.log) | `89b01e166a681534a41e9434dda7b67f7eb5181e07eadd4c0edbee803101bdd6` |
| [fault.log](../evidence/olsen/fault.log) | `40e48d7034a11e27280ef5682807ead760b763b3e5a0e75b991cb8ac5c890473` |
| [pinned.log](../evidence/olsen/pinned.log) | `f3c7497407c35fa644f2662992124a5bacaf340cf36c52922a335a33907dc4d1` |
| [repaired.log](../evidence/olsen/repaired.log) | `a108a5a788f67df1fc67a7fca4798a5ed3d569d3f467f7f1206c312ab672cede` |
| [replay.py](../evidence/olsen/replay.py) | `875dea60315d16ef6c79c4900de7b4937459ea83a99755d062aac6575a6395aa` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-go, golangci/golangci-lint-action, actions/upload-artifact, astral-sh/setup-uv - Update #1731741716](https://github.com/adewale/olsen/actions/runs/45753297846) | dynamic | success |
| [github_actions in /. - Update #1731741586](https://github.com/adewale/olsen/actions/runs/45753293912) | dynamic | success |
| [Mutation Testing](https://github.com/adewale/olsen/actions/runs/45229240487) | schedule | success |
| [github_actions in / for actions/checkout, actions/setup-go, golangci/golangci-lint-action, actions/upload-artifact, astral-sh/setup-uv - Update #1715729027](https://github.com/adewale/olsen/actions/runs/44456241299) | dynamic | success |
| [github_actions in /. - Update #1715728858](https://github.com/adewale/olsen/actions/runs/44456236906) | dynamic | success |
| [Mutation Testing](https://github.com/adewale/olsen/actions/runs/43892576344) | schedule | success |
| [github_actions in / for actions/checkout, actions/setup-go, golangci/golangci-lint-action, actions/upload-artifact, astral-sh/setup-uv - Update #1697451090](https://github.com/adewale/olsen/actions/runs/43152830059) | dynamic | success |
| [github_actions in /. - Update #1697450971](https://github.com/adewale/olsen/actions/runs/43152825272) | dynamic | success |
| [Mutation Testing](https://github.com/adewale/olsen/actions/runs/42644983132) | schedule | success |
| [github_actions in /. - Update #1683220773](https://github.com/adewale/olsen/actions/runs/42037571349) | dynamic | success |
| [github_actions in /. - Update #1683220702](https://github.com/adewale/olsen/actions/runs/42037564197) | dynamic | success |
| [CI](https://github.com/adewale/olsen/actions/runs/42037553605) | push | success |
| [Ruff](https://github.com/adewale/olsen/actions/runs/42037553614) | push | success |
| [Action pinning](https://github.com/adewale/olsen/actions/runs/42037553685) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#7 Fix audit findings: correctness bugs, security, CI, and code quality](https://github.com/adewale/olsen/pull/7) | `cmd/olsen/cli_integration_test.go` |
| [#11 Test audit: seed facet/engine tests, real-SQLite temporal counts and HTTP zero-result test, compile LibRaw tests in CI, DB smoke test](https://github.com/adewale/olsen/pull/11) | `cmd/olsen/cli_integration_test.go` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#16 Bump the github-actions group with 5 updates](https://github.com/adewale/olsen/pull/16) | 3 |
| [#13 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/olsen/pull/13) | 1 |
