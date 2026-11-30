# adewale/visivotab

Extend the fork’s open Manifest V3 migration (#1). Its 59 unit tests passed, but Chromium rejected both browser entry scripts and displayed no photo from a populated cache. A scratch copy declaring both scripts as ES modules rendered the expected photo and registered the refresh alarm. Frozen master is the 2011 GPlusTab extension and contains no test suite.

Frozen default branch `master` at [`55ec3af17b29`](https://github.com/adewale/visivotab/tree/55ec3af17b29f440d7a5f60a6b5c642095042fd3).

## Reviewed scope

Inspected the complete eight-blob master tree, including the README, manifest and both HTML entry points. GitHub names termie/visivotab as the upstream. README:4 credits the original and README:6 names the GPlusTab contributors, the fork’s account and its chosen photoset. Master ended with Ade Oshineye’s 2011-10-29 README update. The 2026 migration and its two Vitest files live on the fork’s unmerged PR #1. Verified all 17 changed paths and 13 selected PR-head source blobs (pr-blobs.txt). Sampled legacy cache publication, the migration’s package entry points and its photo-width boundary. The three JPEG assets and license text were outside these contracts.

**Frozen master extension** — manifest.json:5 selects the tab and manifest.json:8 selects the background page. The eight-blob tree contains no test command or workflow.

The frozen collection returned zero exact-SHA check runs, exact-SHA workflow runs and recent master workflow runs. Replayed the two HTML entry points in offline Chromium 156.0.8078.79 with controlled responses.

**PR #1 unit suites** — PR #1 package.json:7 invokes vitest run. Its vitest.config.js:6 selects Node and line 7 selects test/**/*.test.js. Both suites import the production helper modules.

Local npm test passed both files, 59/59. Cached Vitest 4.1.11 and fast-check 4.9.0 satisfy the package ranges. The PR lockfile pins 4.1.7 and 4.8.0. PR-head check runs, workflow runs and individual commit statuses were empty.

**PR #1 browser entry points** — Audit-only Chromium loopback harness loads the PR's tab HTML and registers background.js as a real web service worker using the mode declared in its manifest. Both trials use the same extension API doubles.

As shipped, both JavaScript entry points raised the classic-script import syntax error. The two-declaration control rendered the cached photo and registered an alarm. The browser administrator disabled unpacked extension installation.

## Findings and retained proof

### A tab on frozen master stays blank if it opens before the first photo arrives

A tab presents a photo from the fork’s selected photoset. The check compares an already-open tab and a newly opened tab after the same valid photo is available.

background.html:43 delivers the photos asynchronously and background.html:63 initializes the cache in that callback. flickrset.html:156 reads it once on DOMContentLoaded and flickrset.html:178 attaches the selection. Before delivery, Chromium recorded a SyntaxError and zero images. After delivery, the first tab still had zero. A second tab displayed the fixture and linked to the correct photo.

Expected behavior comes from README:6 names the photoset and manifest.json:4 describes showing its photos on New Tab. Master specifies no timeout or loading treatment.

Record this legacy behavior under the 2011 revision. Preserve the populated-cache case. The migration owns the current package work.

History comparison — known replay — November 26 product observation “Opening a new tab before the first photo response throws on a fresh cache” and November 29 “A new tab opened during initial loading stays blank.” The shared historical harness was rerun against the verified frozen master blobs.

Evidence classification — witnessed, product behavior.

[background.html L43](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/background.html#L43) [background.html L63](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/background.html#L63) [flickrset.html L156](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/flickrset.html#L156) [flickrset.html L178](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/flickrset.html#L178) [manifest.json L4](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/manifest.json#L4) [README L6](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/README#L6)

### PR #1’s browser cannot load the migrated tab or its background worker

The migration must load its manifest-declared new tab and service worker. With a ready photo, the tab should render it, credit its owner and link to that photo. The worker’s install handler schedules its refresh alarm.

At the PR head, flickrset.html:75 loads flickrset.js as a classic script and manifest.json:9 omits the worker module type. Both entry scripts import modules at line 4. Chromium reported “Cannot use import statement outside a module” for the HTML and worker loaders. The page showed zero images, its link stayed #, and worker registration failed. All 59 Node tests passed on these inputs. Changing only the two loader declarations in the harness rendered the fixture, its credit and matching photo/canonical links, and the worker scheduled refreshPhotoCache.

Expected behavior comes from At the PR head, manifest.json:5 promises a photo on the new tab, manifest.json:7 selects flickrset.html and manifest.json:10 selects background.js. flickrset.js:51 wires the photo and flickrset.js:58 wires the byline. background.js:27 registers installation behavior and background.js:45 names its alarm.

Repair the two browser entry declarations in PR #1 and exercise both shipped entry points with a cached fixture. Retain the helper suites for image layout, photo selection and cache rules.

History comparison — unmatched in reviewed history — November 23 PR #1 recorded the helper-suite strengthening and a TODO-only Playwright example. November 26’s cold-cache observation and November 29’s readiness and DOM-retention findings concerned master. Those sections do not identify this PR’s module-loading failure.

Evidence classification — witnessed, product behavior, missed fault.

The observed target is [PR #1 at 52b668c470a1](https://github.com/adewale/visivotab/tree/52b668c470a1addcab913057bd2dd5daa0335b8a).

[manifest.json L5](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/manifest.json#L5) · [manifest.json L9](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/manifest.json#L9) · [background.js L4](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/background.js#L4) · [background.js L23](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/background.js#L23) · [flickrset.html L75](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/flickrset.html#L75) · [flickrset.js L4](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/flickrset.js#L4) · [test/newtab.test.js L9](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/test/newtab.test.js#L9) · [test/photo-cache.test.js L9](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/test/photo-cache.test.js#L9) · [vitest.config.js L6](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/vitest.config.js#L6)

### PR #1’s 1280-pixel boundary test detects an off-by-one regression

With smaller images enabled and an original URL supplied, 1280 pixels keeps the original. The next whole pixel selects the smaller rendition.

At PR test/photo-cache.test.js:132 the test compares the returned image source against the fixture’s original URL. Its existing focused selection passed on the pinned implementation, failed on >= 1280 with the smaller Flickr rendition, and passed with the equivalent integer comparison >= 1281.

Expected behavior comes from Frozen master background.html:73 establishes the strict cutoff. The migration parses the width as an integer before the comparison at PR src/photo-cache.js:14. The fixture supplies the expected original image URL.

Keep this exact boundary check and its adjacent 1281-pixel example. The entry-point smoke covers a different failure.

History comparison — known replay — November 23 PR #1, matching_prs[0].diff_evidence, explicitly records these two threshold tests in 52b668c. The current three-run control measures their behavior at the 1280 row.

Evidence classification — retained, positive control.

The observed target is [PR #1 at 52b668c470a1](https://github.com/adewale/visivotab/tree/52b668c470a1addcab913057bd2dd5daa0335b8a).

[test/photo-cache.test.js L132](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/test/photo-cache.test.js#L132) · [test/photo-cache.test.js L138](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/test/photo-cache.test.js#L138) · [src/photo-cache.js L14](https://github.com/adewale/visivotab/blob/52b668c470a1addcab913057bd2dd5daa0335b8a/src/photo-cache.js#L14)

## Executed checks

**Baseline** — Exit 0. The original tab recorded a missing-cache SyntaxError and remained blank. A new tab displayed the known photo. The historical harness also reproduced 33 attached background images for 30 stored records and an empty refresh clearing the cache.

```text
node evidence/public/visivotab/default-cache.cjs sources/visivotab
```

**Baseline** — Exit 0. Both PR test files passed, 59 tests total, on Node 24.22.3. The source ledger records the verified PR blob IDs.

```text
In /tmp/visivotab-pr1-a7Nac5/native, env npm_config_offline=true npm_config_update_notifier=false npm test. Source inputs: python3 evidence/public/visivotab/get-pr.py /tmp/visivotab-pr1-a7Nac5/pinned. The private checkout used a copied, preexisting dependency tree.
```

**Fault** — Exit 1 on the actual PR declarations. Chromium rejected the static imports for the page and worker. Zero images or credits appeared, the byline stayed #, and no worker registered.

```text
timeout 20s node evidence/public/visivotab/package-launch.cjs /tmp/visivotab-pr1-a7Nac5/pinned as-shipped
```

**Control** — Exit 0. The same fixture and source bodies produced one image, credit “Garden path by Adewale Oshineye”, matching byline and canonical photo URLs ending /47, and a registered worker that requested refreshPhotoCache.

```text
timeout 20s node evidence/public/visivotab/package-launch.cjs /tmp/visivotab-pr1-a7Nac5/pinned module
```

**Baseline** — Exit 0. The one selected 1280-pixel example retained the fixture’s original URL.

```text
python3 evidence/public/visivotab/threshold.py /tmp/visivotab-pr1-a7Nac5/native baseline
```

**Fault** — Exit 1. The >= 1280 fault selected the smaller Flickr rendition at the exact cutoff, failing the named source-URL assertion.

```text
python3 evidence/public/visivotab/threshold.py /tmp/visivotab-pr1-a7Nac5/native fault
```

**Allowed** — Exit 0. The equivalent >= 1281 integer comparison preserved the selected behavior.

```text
python3 evidence/public/visivotab/threshold.py /tmp/visivotab-pr1-a7Nac5/native allowed
```

## Invariant owner and independent checks

PR #1’s manifest and HTML separately choose the browser’s script type. The Node package’s module setting does not configure either browser loader. Declare each entry’s module type with the entry itself. A page and worker launch check can still detect an omitted script or broken import, while the width examples protect image choice independently.

## Proposed pull requests

### Extend · Load both Manifest V3 entry points as modules and smoke-test extension startup

Extend the fork’s migration. Declare modules for the tab script and background worker, then open the declared tab with a known cached photo and observe the worker register its refresh alarm. Accept either equivalent module wiring or bundled classic scripts when both entries execute and the photo and credit match.

Open PR #1 at verified head 52b668c470a1addcab913057bd2dd5daa0335b8a owns the manifest, both entry scripts, both helper modules, the HTML and both Vitest files. Its saved file list contains all 17 changes. No second PR is needed.

## Limits

- Unpacked installation was unavailable because Chromium’s administrator policy disables it (unpacked-install.txt). The PR harness used real Chromium script parsing, DOM, service-worker registration and loopback HTTP. Its worker prelude supplied Chrome event, alarm and storage APIs and a synthetic empty Flickr response. The tab received an independent populated storage fixture. End-to-end service-worker-to-tab handoff and Chrome Web Store behavior were unverified.
- The unit suites ran on cached semver-compatible dependency versions. Live Flickr, the historical +1 integration and browser installation were outside the executed controls.

## Tooling observation

A fork’s frozen default and its only open migration can have different runtime and test owners. Pin findings, source links and receipts to each revision so a passing PR helper suite and a failing PR artifact cannot be assigned to the legacy branch.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/README) | `3d3f5a108f6e1405b9b3d92b46ad54c2d4e17c19` |
| [manifest.json](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/manifest.json) | `8487b9831efd523b01173c20bdfff1b0086cfd4b` |
| [background.html](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/background.html) | `b918ad9c60143dbdb472088052fa4f2d161bf284` |
| [flickrset.html](https://github.com/adewale/visivotab/blob/55ec3af17b29f440d7a5f60a6b5c642095042fd3/flickrset.html) | `528be83e753b0926e63366783f806302662e8223` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [browser-as-shipped.txt](../evidence/visivotab/browser-as-shipped.txt) | `776c3c280c7c71d5fb27a5b9e95e3c80df1045b5a3c311146eb290b71546fdd9` |
| [browser-module.txt](../evidence/visivotab/browser-module.txt) | `6004c091bf9327646c90eaa2346ea4adafd3ad54c3923ef63b705705f4dd117e` |
| [default-cache.cjs](../evidence/visivotab/default-cache.cjs) | `d5545b9a8f6442f6a01bc807f5a9b53120a4d2980982ae7ea18bf84be395ee0a` |
| [default-replay.txt](../evidence/visivotab/default-replay.txt) | `369dffa31f8408b728e04e7058fdded2b368d6e766efdc11aecb708d6f88bd8b` |
| [get-pr.py](../evidence/visivotab/get-pr.py) | `898fb6c574ce791b3c97ff1d04e93f02dde681061cfd23ea9fecf6772fa107c5` |
| [native-vitest.txt](../evidence/visivotab/native-vitest.txt) | `786953c1d9b24c0e134817183c4853ea00c5d35c57743f2b16266268220f568d` |
| [package-launch.cjs](../evidence/visivotab/package-launch.cjs) | `51727f540c37559c9c9d4b5be7c7e55b37e2f48062ba9a56a9fe0e0e5a3a8486` |
| [pr-blobs.txt](../evidence/visivotab/pr-blobs.txt) | `9921110332aaea342d4cdde5281b14e9062947e9ca83be38f20d4c655e7ee5bc` |
| [pr-source-lines.json](../evidence/visivotab/pr-source-lines.json) | `3b52f86a2a99ee38d36b0f235c30f66dc8f270b3f5f795a48ebb418f15a28acc` |
| [threshold-allowed.txt](../evidence/visivotab/threshold-allowed.txt) | `523230c6b0f6c76e017f07af3b89a7093780868688ec7223241318fb868cd33e` |
| [threshold-baseline.txt](../evidence/visivotab/threshold-baseline.txt) | `84bc1b74735bc50d1045d0025e08a9bf7c8661cb5f8e3186724824fdd0713643` |
| [threshold-fault.txt](../evidence/visivotab/threshold-fault.txt) | `7bbb2b012d06336eefa8236b3821cf9d9da7ec9a965067b3b9d4b54435342a56` |
| [threshold.py](../evidence/visivotab/threshold.py) | `d52dd4da5a5a239a5eed2df7aad24906868c2d82b928914e037cb8c7fe50d47a` |
| [unpacked-install.txt](../evidence/visivotab/unpacked-install.txt) | `a2675f525a4edba7a4c3657ea6a37d7d9404dee8fc7c3b0e988046a791b4b91f` |

The GitHub snapshot returned no check-run records for the frozen commit.

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#1 Migrate extension to Chrome Manifest V3](https://github.com/adewale/visivotab/pull/1) | 17 |
