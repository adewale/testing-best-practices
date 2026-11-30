# adewale/atlas

At 273 K, Phase Landscape tells readers 105 elements are solid while its ruler reports 90 solid and 15 unknown. The pinned data contains 15 elements with neither threshold. Separately, all 19 phase tests accepted a fault that leaves francium solid at its documented melting point when its boiling point is missing. The clean classifier handled that transition correctly.

Frozen default branch `main` at [`5a20e31b0adc`](https://github.com/adewale/atlas/tree/5a20e31b0adcb83f0958fa27043e73e9b435da81).

## Reviewed scope

The frozen tree contains 1,201 files, including 55 Vitest test files and 37 Playwright specs under tests/. Sampled the phase classifier, its real grid input, and the desktop Phase Landscape explanation and ruler. The two boundaries connect a documented single-threshold fallback to a temperature users can select, and published element counts to the records readers see.

**Phase examples and generated properties** — .github/workflows/ci.yml:45 runs npm run test -- --exclude tests/performance.test.ts on main pushes and pull requests. package.json:15 invokes Vitest and vitest.config.ts:15 includes the phase file.

The exact main SHA's CI push run 42037201638 completed successfully on November 5, as did check job 127278317043. Local Vitest 4.1.11 ran the unchanged 19-test file using a reduced Node configuration and cached fast-check 4.6.0.

**Desktop Chromium interaction** — .github/workflows/ci.yml:64 selects the desktop Playwright project. playwright.config.ts:14 serves Wrangler's built preview in CI. tests/e2e/temperature-slider.spec.ts:87 selects the iron cell before and after a real pointer click.

Same green exact-SHA main job. The unchanged iron-cell case ran with Playwright 1.58.2 and Chromium 156 against an isolated page containing the real intro, ruler, phase calculation, 118 records and grid. It passed with both versions of the intro and failed at line 104 when the grid classification stayed at 273 K.

## Findings and retained proof

### The STP introduction and ruler give different solid counts

Readers should be able to reconcile the introductory STP explanation with the classifications displayed at the default 273 K. Atlas assigns unknown when neither physical threshold is available.

src/pages/PhaseLandscape.tsx:89 sets the introductory total to 105 solid. The same component initializes 273 K at line 110, classifies each record at line 124, and renders the tally at line 265 and the intro at line 381. Chromium rendered the actual introductory SVG and ruler. Its agreement check exited 1 on 105 versus 90, with 2 liquid, 11 gas and 15 unknown. Changing only the intro in memory to report 90 solid and 15 unknown made the same check pass. tests/e2e/visualization-pages.spec.ts:22 asserts the 118 cells. That count remains meaningful independently of the four phase counts.

Expected behavior comes from src/lib/phase.ts:9 defines the missing-data policy. src/lib/data.ts:13 supplies the actual grid records. Independently counting records where both fields are null in data/generated/grid-elements.json:1 gives 15, from Rf through Og. This establishes missing data in Atlas and makes no physical phase claim about those elements.

Make any numeric claims about the chart use its STP classification, or explain in words how missing measurements affect the display. Keep grid enrollment and the pointer-driven colour check. The latter failed at tests/e2e/temperature-slider.spec.ts:104 when iron's fill stayed #0f0f0f after a click. A component acceptance case can verify a missing-data example and the displayed totals while allowing different wording.

History comparison — unmatched in reviewed history. November 26 atlas-01 covered visual-baseline selection and atlas-03 covered payload composition. November 29's Atlas report reproduced the landmark-drag reset on this page. Those mechanisms do not explain disagreement between editorial counts and measured records.

Evidence classification — witnessed, product behavior.

[tests/e2e/visualization-pages.spec.ts L22](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/e2e/visualization-pages.spec.ts#L22) [data/generated/grid-elements.json L1](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/data/generated/grid-elements.json#L1) [src/pages/PhaseLandscape.tsx L89](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/pages/PhaseLandscape.tsx#L89) [src/lib/phase.ts L9](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/phase.ts#L9) [src/lib/data.ts L13](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/data.ts#L13)

### The melting-only case omits the transition temperature

If only the melting point is known, the model uses solid below that point and liquid at or above it. Francium in the actual grid has a melting point of 300 K and no boiling point.

tests/phase.test.ts:25 pins equality with both values present. The melting-only rows at tests/phase.test.ts:43 use 100 and 600 around 500. The generated checks at lines 95, 105 and 125 check the phase vocabulary or use both thresholds. Changing only the melting-only comparison at src/lib/phase.ts:33 from < to <= left all 19 tests green. A separate check at 299, 300 and 301 K observed solid/solid/liquid and failed. The clean classifier and an equivalent if/return rewrite both yielded solid/liquid/liquid.

Expected behavior comes from tests/phase.test.ts:42 explicitly states the inclusive fallback. The independent test values come from the Fr record in data/generated/grid-elements.json:1. The page's 10 K pointer increments can select 300 K at src/pages/PhaseLandscape.tsx:169.

Add the exact melting point to the existing partial-data table. Retain the two-threshold equality examples and interior progression property. The failing variant was seeded in a scratch copy. The pinned classifier returned the documented phase.

History comparison — unmatched in reviewed history. November 26 listed tests/phase.test.ts in its scope without a finding for this boundary. Its atlas-03 concerned bundle imports. November 29's landmark-drag finding concerns how the slider commits input, independently of phase equality.

Evidence classification — witnessed, missed fault.

[data/generated/grid-elements.json L1](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/data/generated/grid-elements.json#L1) [src/pages/PhaseLandscape.tsx L169](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/pages/PhaseLandscape.tsx#L169) [tests/phase.test.ts L42](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/phase.test.ts#L42) [tests/phase.test.ts L25](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/phase.test.ts#L25) [tests/phase.test.ts L43](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/phase.test.ts#L43) [src/lib/phase.ts L33](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/phase.ts#L33)

## Executed checks

**Baseline** — Exit 1 on the clean page. Chromium observed 105 solids in the introductory text against 90 solids in the tally. A separate record count confirmed all 15 missing-threshold entries.

```text
From the audit root, node evidence/public/atlas/stp-summary.cjs baseline
```

**Control** — Exit 0 after the in-memory intro said 90 solid and 15 unknown. The classifier, shipped data, ruler and text renderer were identical.

```text
From the audit root, node evidence/public/atlas/stp-summary.cjs control
```

**Baseline** — Unchanged tests/phase.test.ts passed 19/19, exit 0. The independent three-temperature francium check exited 0.

```text
From the audit root, python3 evidence/public/atlas/phase-trials.py, baseline trial
```

**Fault** — The melting-only <= comparison passed 19/19, exit 0. The independent francium check exited 1 at 300 K, where the result was solid and the expected phase was liquid.

```text
From the audit root, python3 evidence/public/atlas/phase-trials.py, fault trial
```

**Allowed** — An equivalent two-return branch passed 19/19 and the independent three-temperature check, both exit 0.

```text
From the audit root, python3 evidence/public/atlas/phase-trials.py, allowed trial
```

**Baseline** — The unchanged Playwright case clicking ruler changes cell colours passed on the clean page and the corrected-copy variant, exit 0 for each.

```text
From the audit root, python3 evidence/public/atlas/slider-test.py, baseline and control trials
```

**Fault** — Forcing the element map to classify at 273 K after a click made the same native case fail at line 104, exit 1. Iron retained its original #0f0f0f fill. The outer controller exited 0 after observing the expected three statuses.

```text
From the audit root, python3 evidence/public/atlas/slider-test.py, grid-fault trial
```

## Invariant owner and independent checks

PhaseLandscape owns publication of both the introductory explanation and the live annotation. Its existing phase map and per-phase counts can also construct the STP data summary. Compute that summary at the default temperature so dragging the ruler does not silently redefine STP. Retain an independent check for missing source measurements, a literal expectation at the melting threshold, and a browser click through to the grid colour.

## Proposed pull requests

### Create · Align Phase Landscape’s STP explanation and pin the melting-only transition

Keep the changes with the Phase Landscape and its classifier. Acceptance is an internally consistent STP explanation, preserved unknowns, a passing Fr example at 300 K, and a failing assertion for the <= fault. The existing desktop ruler-to-cell colour test should continue to pass.

All four frozen open PR heads and complete path lists were checked. #46 changes drop-cap and grid bundle tests, including tests/regression.test.ts. #41 changes visual baselines and their spec. #42 changes the Ruff workflow and #45 updates action pins. The proposed changes belong to the phase classifier, its unit test and the phase page.

## Limits

- Local Vitest used the pinned 4.1.11 runner and test source with Node 24, fast-check 4.6.0 and a Node-only config. The project locks fast-check 3.23.2 and uses jsdom, React plugin setup and node-canvas. The full CI configuration was not rerun locally.
- The browser harness executed the desktop page with real intro text, grid and ruler. It substituted page chrome, list view, navigation and title hooks. The full Wrangler route, mobile touch, full Playwright suite and visual baselines were outside this sample.

## Tooling observation

An observation at an exact threshold must also be paired with the metadata shape that selects its branch. The existing equality example and 900 generated runs per invocation left the reachable 300 K francium transition unchecked.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/.github/workflows/ci.yml) | `033a8fd6b7a8114dc46a7cce24b61058aad7c5dd` |
| [README.md](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/README.md) | `1fd0b10bc6cbe8d963b802f4bf196e5bcc6147a8` |
| [data/generated/elements.json](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/data/generated/elements.json) | `3267634c77832e2b3058d7b2826261f9d857666b` |
| [data/generated/grid-elements.json](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/data/generated/grid-elements.json) | `61d48366624d1b7f9c6f389048d2303160048cba` |
| [package-lock.json](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/package-lock.json) | `3bc4e2e4db4084770424799e1f30d1735a31cd9c` |
| [package.json](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/package.json) | `739e7026edd9cbfc7a7360954a7601e6fafac6d2` |
| [playwright.config.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/playwright.config.ts) | `747b5b9ff878f7685a6657a4255368be930f8b82` |
| [src/components/IntroBlock.tsx](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/components/IntroBlock.tsx) | `7d83f7733d2ea778711c3ea2c36760bebb84196a` |
| [src/components/PeriodicTableGrid.tsx](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/components/PeriodicTableGrid.tsx) | `a60fbf05a926be26a7361a38948091aff16abc30` |
| [src/components/PretextSvg.tsx](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/components/PretextSvg.tsx) | `76ad2013ef6b2abb0ae0e93d46b1421a235edb36` |
| [src/hooks/useFontsReady.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/hooks/useFontsReady.ts) | `b6d2386a72b4a3fd4aa3efda0c5da8171826887a` |
| [src/hooks/useIsMobile.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/hooks/useIsMobile.ts) | `dd016ef2a7cde6bfe597dacd13ebbecb59028dc2` |
| [src/hooks/usePretextLines.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/hooks/usePretextLines.ts) | `969c54ac5fe7b7b43932c412f465895e9ec8ece6` |
| [src/lib/data.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/data.ts) | `d2cbd1f93283fb1443b949a30b5c596fc7bdd5e6` |
| [src/lib/grid.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/grid.ts) | `7d3b54dbb8d7dbf60b582171baf86d696eae2359` |
| [src/lib/gridColors.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/gridColors.ts) | `391920fc8114112239bbc37f7ff1e3ec0c1c2d7e` |
| [src/lib/measurement-cache.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/measurement-cache.ts) | `050023420ba12b3c3c6cdbdd822353b42d58bdc0` |
| [src/lib/phase.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/phase.ts) | `e7eeae66a4d6a00d1f4bbec2f81c9fb579a96b2a` |
| [src/lib/pretext.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/pretext.ts) | `c6ad65a3f1005b1f202781aab3bf929d7d415f0f` |
| [src/lib/theme.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/theme.ts) | `3e9c5628509c11ec52b90a7d7a63816dfffea2fe` |
| [src/lib/transitions.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/transitions.ts) | `65a706599a01ae80c2df4d548187727625765776` |
| [src/lib/types.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/lib/types.ts) | `144a911a295b96628dc5eecc016f2be35e6ca0da` |
| [src/pages/PhaseLandscape.tsx](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/src/pages/PhaseLandscape.tsx) | `8bdf0992f05ef7e459b662d054296d96c4f9b3c9` |
| [tests/e2e/fixtures.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/e2e/fixtures.ts) | `d7dea68600fa1e1c87dc9c92d698fff2054441f0` |
| [tests/e2e/temperature-slider.spec.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/e2e/temperature-slider.spec.ts) | `8eac4a7e25b95cbbe4a804a13a10936bdaa89f37` |
| [tests/e2e/visualization-pages.spec.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/e2e/visualization-pages.spec.ts) | `69a470273c7d43721a3715599825fc833d67941d` |
| [tests/fonts/index.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/fonts/index.ts) | `ebe72fe593f3c42db0cdf26d643054826ae9e7ac` |
| [tests/phase.test.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/phase.test.ts) | `45ab55e0722e70ab3dc7aa6c51c5d1bd7dfee326` |
| [tests/setup.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/tests/setup.ts) | `b510a4f4b8ee08777baa4fbfe74e3efea2443289` |
| [vitest.config.ts](https://github.com/adewale/atlas/blob/5a20e31b0adcb83f0958fa27043e73e9b435da81/vitest.config.ts) | `6f74119c3d5a34dcb28474e6b459f26da8cc0a23` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [phase-trials.py](../evidence/atlas/phase-trials.py) | `a25149b6f7257b8f3687aaaea234f8a1ad03b883316d99730aa33b18cebc2bee` |
| [phase-trials.txt](../evidence/atlas/phase-trials.txt) | `078e8ee7789aed9bf871e174c582bae6903cd89890e069e79c9ef5ab1da2d7f5` |
| [slider-test.py](../evidence/atlas/slider-test.py) | `c162cda7fef8f1c5ecef17a2672574b521e6a07bedb633f42e2314ac8e9df71b` |
| [slider-test.txt](../evidence/atlas/slider-test.txt) | `6570cad54c02250616ab993fed6ac29f52a0311a9a4495297123ee5a4798bcf8` |
| [stp-baseline.txt](../evidence/atlas/stp-baseline.txt) | `b9543244e0268d5055e5583c544cb1a938a536fe663941050139747ad9574d71` |
| [stp-control.txt](../evidence/atlas/stp-control.txt) | `04c111de030dee8f086e34f95f993321228a4dff94561e89b2a038aeabd7e581` |
| [stp-summary.cjs](../evidence/atlas/stp-summary.cjs) | `800b87f8e1ad53030b8f2a374734e7cdcbe3007badc61ec523802368a99701fc` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact, astral-sh/setup-uv - Update #1733447514](https://github.com/adewale/atlas/actions/runs/45901274432) | dynamic | success |
| [github_actions in /. - Update #1733447439](https://github.com/adewale/atlas/actions/runs/45901274539) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact, astral-sh/setup-uv - Update #1717320302](https://github.com/adewale/atlas/actions/runs/44623419543) | dynamic | success |
| [github_actions in /. - Update #1717320194](https://github.com/adewale/atlas/actions/runs/44623414857) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact, astral-sh/setup-uv - Update #1699320612](https://github.com/adewale/atlas/actions/runs/43314828617) | dynamic | success |
| [github_actions in /. - Update #1699320468](https://github.com/adewale/atlas/actions/runs/43314825346) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact, astral-sh/setup-uv - Update #1684021994](https://github.com/adewale/atlas/actions/runs/42116835948) | dynamic | success |
| [github_actions in /. - Update #1684021908](https://github.com/adewale/atlas/actions/runs/42116831810) | dynamic | success |
| [github_actions in /. - Update #1683218383](https://github.com/adewale/atlas/actions/runs/42037214549) | dynamic | success |
| [github_actions in /. - Update #1683218364](https://github.com/adewale/atlas/actions/runs/42037213455) | dynamic | success |
| [Ruff](https://github.com/adewale/atlas/actions/runs/42037201633) | push | success |
| [CI](https://github.com/adewale/atlas/actions/runs/42037201638) | push | success |
| [Action pinning](https://github.com/adewale/atlas/actions/runs/42037201642) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#28 Add accessibility, keyboard nav, and view toggle features](https://github.com/adewale/atlas/pull/28) | `tests/e2e/temperature-slider.spec.ts`, `tests/e2e/visualization-pages.spec.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#45 Bump the github-actions group with 4 updates](https://github.com/adewale/atlas/pull/45) | 3 |
| [#46 Test drop-cap rendering and grid payloads through their real owners](https://github.com/adewale/atlas/pull/46) | 4 |
| [#42 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/atlas/pull/42) | 1 |
| [#41 Commit the Linux visual baselines rendered by CI](https://github.com/adewale/atlas/pull/41) | 9 |
