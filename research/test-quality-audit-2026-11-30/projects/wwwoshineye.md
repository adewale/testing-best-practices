# adewale/wwwoshineye

The personal site has no repository-owned test suite. Its directly addressable search page still tells visitors “Loading” after its script request has failed. An offline Chromium replay confirmed the November 29 finding and two temporary fallback variants preserved successful widget startup. The homepage manifest also advertises a size that the shipped icon actually contains.

Frozen default branch `master` at [`a4a987608a2d`](https://github.com/adewale/wwwoshineye/tree/a4a987608a2d3dfdcfd517497d764484cd6758f8).

## Reviewed scope

The complete tree contains 100 files, including 95 under static/ and 62 under static/software/. Reviewed the two App Engine entry scripts, the publication rules, the search page, the homepage manifest and its ICO, and a sample of the historical software. README:1 identifies the personal site, static/humans.txt:1 names its maker, and static/software.html:28 points software visitors to GitHub. The repository is unarchived. The October 20, 2025 head changed only README, per the same-SHA November 26 evidence/wwwoshineye/head.json. The Python 2.2 test() at static/software/memoisation.py:18 times example calls and prints their result at line 24. The historical example calls it at static/software/memoisation.py:45. The site registers main.py and redirect.py at app.yaml:41 and app.yaml:45.

**Repository-owned checks** — The complete tree and README:1 contain no site test entry or Actions workflow. TODO:3 records search as outstanding work.

The November 30 GitHub snapshot for a4a987608a2d3dfdcfd517497d764484cd6758f8 returned zero exact-SHA check runs, zero exact-SHA workflow runs, and zero recent master workflow runs. There is no recorded job result.

**Search page in an offline browser** — From the audit root, python3 -uB evidence/public/wwwoshineye/search_load.py sources/wwwoshineye. This audit-side replay selects the HTML using app.yaml:17, serves it in memory, and intercepts every browser request.

Chromium 156.0.8078.79 rendered a controlled widget on success. On a reset of the initial provider script, the clean pinned page retained its pending text and the replay exited 1. Both temporary fallback variants exited 0.

**Published icon metadata** — Local JSON parse and Pillow ICO decode of the manifest entry selected by the homepage. app.yaml:33 and app.yaml:37 map the icon and manifest.

The decoder opened the pinned ICO and found its advertised 32×32 frame. Exit 0. This is a local asset observation.

## Findings and retained proof

### Search stays on “Loading” after the loader request fails

Once the initial search-script request has failed, visitors need a visible failure state. A successful load should still draw the widget.

On the pinned page, Chromium saw “Loading” before release of the script. When the request was reset, the document reached complete, static/search.html:9 raised “google is not defined”, and #cse still read “Loading”. On the successful local provider response, static/search.html:10 registered the callback and #cse displayed the stand-in widget. In temporary copies a guarded startup preserved that success and displayed either of two explanatory messages on reset.

Expected behavior comes from TODO:3 names the broken page. app.yaml:17 publishes /search.html. static/search.html:6 presents “Loading” while awaiting the provider and static/search.html:15 draws the widget on success. The browser’s settled request and completed document independently establish that the initial load has finished.

Give the page an explicit loader-failure outcome and retain the existing successful draw. Check that a visitor gets a visible explanation on failure and that alternate wording is accepted.

History comparison — known replay. The November 29 state audit, “Search stays at ‘Loading’ after its loader fails”, witnessed the same initial-script failure. This run reused its offline browser harness on the same SHA and added repaired, alternate-copy and empty-message controls. The November 26 report’s contracts_reviewed covered static paths and left search/widget execution unobserved. The November 23 all-PR catalogue recorded zero PRs.

Evidence classification — witnessed, product behavior.

[static/search.html L6](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/search.html#L6) [static/search.html L15](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/search.html#L15) [static/search.html L9](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/search.html#L9) [static/search.html L10](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/search.html#L10) [app.yaml L17](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/app.yaml#L17) [TODO L3](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/TODO#L3)

### The manifest advertises a real frame in the shipped icon

A visitor following the homepage manifest gets an icon declaration that describes an available image size.

Pillow decoded the actual static/favicon.ico and reported ICO {(32, 32)}. Its size agrees with the declared token. The comparison only required the advertised size to be present.

Expected behavior comes from static/theAbode.html:4 links the manifest, static/manifest.json:17 names /favicon.ico and static/manifest.json:18 declares 32x32. app.yaml:33 and app.yaml:37 give the corresponding file mappings. The ICO directory supplies the independent size.

Retain the current asset and declaration. No change is warranted for this publication contract.

History comparison — no finding. The November 26 report’s contracts_reviewed verified the manifest and icon targets by file existence. This sample decoded the ICO to verify the declared size.

Evidence classification — retained, positive control.

[static/manifest.json L17](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/manifest.json#L17) [static/manifest.json L18](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/manifest.json#L18) [static/theAbode.html L4](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/theAbode.html#L4) [app.yaml L33](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/app.yaml#L33) [app.yaml L37](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/app.yaml#L37)

## Executed checks

**Baseline** — Exit 1. The successful stub rendered its widget. The initial loader reset produced net::ERR_CONNECTION_RESET, the document completed, the page raised “google is not defined”, and #cse still read “Loading”.

```text
python3 -uB evidence/public/wwwoshineye/search_load.py sources/wwwoshineye
```

**Control** — Exit 0. The temporary guarded page displayed “Search is unavailable.” on reset, with no uncaught page error. The widget still rendered on the successful response.

```text
python3 -uB evidence/public/wwwoshineye/fallback_control.py sources/wwwoshineye 'Search is unavailable.'
```

**Allowed** — Exit 0. The alternate explanatory copy appeared on reset and the healthy path still displayed the widget.

```text
python3 -uB evidence/public/wwwoshineye/fallback_control.py sources/wwwoshineye 'Could not load search. Try again later.'
```

**Fault** — Exit 0 from the historical audit harness even though #cse became empty on reset. Its final condition only rejects “Loading”. This measures the out-of-repository replay’s assertion.

```text
python3 -uB evidence/public/wwwoshineye/fallback_control.py sources/wwwoshineye ''
```

**Baseline** — Exit 0. /favicon.ico 32x32 ICO {(32, 32)}.

```text
python3 -B -c 'import json; from pathlib import Path; from PIL import Image; folder=Path("sources/wwwoshineye/static"); icon,=json.loads((folder/"manifest.json").read_text())["icons"]; asset=Image.open(folder/icon["src"].removeprefix("/")); asset.load(); print(icon["src"], icon["sizes"], asset.format, asset.ico.sizes()); assert tuple(map(int,icon["sizes"].split("x"))) in asset.ico.sizes()'
```

## Invariant owner and independent checks

The inline startup in static/search.html:9 owns the transition from the pending placeholder. It can select either an available provider and widget draw or an unavailable message after the initial script settles. The browser owns request completion, so preserve the independent healthy-response and failed-request observations.

## Proposed pull requests

### Create · Show a visible fallback when the search loader fails

Limit the change to the published search page named in TODO:3. With the initial loader reset, the pending text should give way to an explanation and startup should finish without an uncaught error. With a functioning response, the existing callback should still render the widget. A blank container should fail the regression check. Both observed fallback wordings satisfy it.

The frozen open-PR list is empty. The November 23 all-state PR catalogue also contained zero PRs. The November 29 state audit already described this page-level repair.

## Limits

- app.yaml:3 declares Python 2.7. Python 2, dev_appserver.py and the App Engine webapp import were unavailable locally. The source at main.py:8 and main.py:15 describes the two homepage aliases, and redirect.py:11 and redirect.py:15 describe the profile redirect. HTTP status, path normalization and deployment were unverified.
- The provider success path used a local stand-in. The browser exercised an initial loader reset. Live search results, later provider failures, and external links were outside the run. Downloadable archives were inventoried by path.

## Tooling observation

The November 29 replay’s final assertion at search_load.py:102 accepted an empty result. It distinguished the original stale “Loading” bug, but an exit 0 alone could not establish that a repair explained the failure. Inspect the displayed message, include a blank-message fault, and accept multiple meaningful phrasings.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/README) | `bfa2d7ed79f74c7a60ed6c4233ba06e0346315f4` |
| [TODO](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/TODO) | `952e8fa49dbfb5db43a901e82643fd6472cbc56e` |
| [app.yaml](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/app.yaml) | `f686f0eff6468acd404d845415956fe1de270a11` |
| [main.py](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/main.py) | `67e6167e430338381f17d7f8c714073abf82f0f6` |
| [redirect.py](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/redirect.py) | `14a8e7407074a4567ef629b602c3add22960c737` |
| [static/about.html](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/about.html) | `cd3dc7cbf7f38338d8353946ecf4bd3441af9461` |
| [static/css/smallscreen.css](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/css/smallscreen.css) | `5465501c816407e72837f78819ef5debc569e5eb` |
| [static/favicon.ico](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/favicon.ico) | `b97a6a8de4cb8d1439fb84cfcaf457a020af8b1b` |
| [static/humans.txt](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/humans.txt) | `64fe2cde5c4d09fed9e7eba088d4c9913090ffea` |
| [static/manifest.json](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/manifest.json) | `b16cfe2467a2bea0c00319b2edf0a997acea0122` |
| [static/search.html](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/search.html) | `063bfdc8684aa97d922b8f10b2334a6af680f78d` |
| [static/software.html](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/software.html) | `9037bab9b56c372d6687ea4e300ac7806a37d84a` |
| [static/software/memoisation.py](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/software/memoisation.py) | `0fbe1db49e34cda49366c535c7c5d76cb2c058ca` |
| [static/theAbode.html](https://github.com/adewale/wwwoshineye/blob/a4a987608a2d3dfdcfd517497d764484cd6758f8/static/theAbode.html) | `56298d55ec9e68e27ae25eb6f85b618bb3ac6cbe` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [fallback_control.py](../evidence/wwwoshineye/fallback_control.py) | `6081b83aad3d2bb0ac0f1185028cd71323380b10dc3dad4458b42480d80f4d5f` |
| [manifest-icon.txt](../evidence/wwwoshineye/manifest-icon.txt) | `f0cdfd51ee20e6d343ea82bbe68dc1fa1fe414ab0af0c3300ed0de966f0ee8d9` |
| [search-alternate.txt](../evidence/wwwoshineye/search-alternate.txt) | `e59bccd7239d3382bc2d6abe8b47b82482eae549d099ca279827e527786a6010` |
| [search-empty.txt](../evidence/wwwoshineye/search-empty.txt) | `33343e964cca0f37e5ebc10e17c9b1f0f42da235168e6816902e20e72a67604d` |
| [search-pinned.txt](../evidence/wwwoshineye/search-pinned.txt) | `ed7a7e7540b13db66c6d07e52c6618566ee487da68c392fd3fb44f03058b055f` |
| [search-repaired.txt](../evidence/wwwoshineye/search-repaired.txt) | `1cae1d56174d2e0d2155061bff9c3a7b4512462d6a3c095fdaaa0b62a702ae01` |
| [search_load.py](../evidence/wwwoshineye/search_load.py) | `e5cb3fcfaf8c232341ae0011efd92aec44a171ed336db604420f587e05189f61` |

The GitHub snapshot returned no check-run records for the frozen commit.
