# adewale/slide-maker

The static and rendered checks both accepted translucent body text that Chromium painted at 2.81:1 contrast, below the required 4.5:1. Both rejected an opaque token that painted the same pixels. The static linter also rejected a valid shorthand for a 14:1 charcoal. Repair the contrast calculation in both checkers and retain their ordinary opaque-color controls.

Frozen default branch `main` at [`5bb2317cc2c7`](https://github.com/adewale/slide-maker/tree/5bb2317cc2c7d928d107f74e414dffd7e43087cf).

## Reviewed scope

The frozen tree has 343 blobs, six Actions workflows, nine gallery decks and one Node unit-test file. Reviewed the body-text contrast rule in the fast static and weekly rendered tiers. Used the complete 18-file examples/demo as the static fixture and a single local 16px paragraph on its opaque background for the rendered checker. Separately read the acceptance contract, CSS declarations, threshold calculations, runner and unit assertions.

**Static deck validation and unit tests** — verify/fast-gates runs npm run lint, npm run gate-check and npm test on main pushes and pull requests (.github/workflows/verify.yml:22, .github/workflows/verify.yml:50, .github/workflows/verify.yml:62).

Exact-SHA fast-gates job 127280788147 passed November 5. Locally all 13 native unit tests passed and the unmodified demo passed the public lint command.

**Rendered contrast** — The Monday schedule and manual dispatch run a full build followed by python3 tools/build-and-verify.py --rendered --mobile (.github/workflows/rendered-gate.yml:10, .github/workflows/rendered-gate.yml:38). Sampled node tools/render-gate.mjs directly on a local slide-shaped HTML fixture.

The exact-SHA rendered jobs on November 9, 16 and 23 failed. The latest was job 137888056215. The local controls exercised the native desktop checker on slide 1; the hosted failures are independent of these controls.

## Findings and retained proof

### Foreground opacity changes the contrast verdict for identical pixels

Body text needs 4.5:1 effective contrast. On a known opaque background, equivalent CSS colors should receive the same result.

With #00000066 on #f4f0e8, deck-lint printed 18.5:1 and exited 0. The rendered gate sampled the paragraph and exited 0 with no contrast finding. Its screenshot contained foreground RGB(146,144,139), identical to opaque #92908b, at 2.806:1. Both gates rejected the opaque control. The source rule admits alpha hex at tools/deck-lint.mjs:895, reads only the first three channel pairs at tools/deck-lint.mjs:320 and falls back to luminance 0.5 for the four-digit case at tools/deck-lint.mjs:338. It rejected #222f at 1.7:1, while #222222 painted the same pixels at 13.998:1. The browser sampler parses opacity at tools/render-gate.mjs:101 and passes only fg.rgb to the ratio at tools/render-gate.mjs:117.

Expected behavior comes from README.md:93 and skills/slide-maker/ACCEPTANCE_CHECKLIST.md:104 specify the threshold. The demo declares both colors in examples/demo/styles/tokens.css:7 and applies them together in examples/demo/styles/theme.css:6. An independent calculation used sampled Chromium screenshot pixels for the solid foreground swatch and its background.

Repair both public contrast checks. Include equivalence pairs at the 16px body-text boundary while preserving the opaque failure and success as controls.

History comparison — unmatched in reviewed history. November 23 PRs #2 and #14 calibrated brightness, navigation and gate execution. November 26 slide-maker-01 and slide-maker-02 concerned viewport/slide selection and failure reporting. The present checker visited the intended slide and evaluated the wrong color. The November 29 report concerns build destination collisions and verifier discovery.

Evidence classification — witnessed, missed fault, rejected allowed change.

[skills/slide-maker/ACCEPTANCE_CHECKLIST.md L104](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/skills/slide-maker/ACCEPTANCE_CHECKLIST.md#L104) [examples/demo/styles/tokens.css L7](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/styles/tokens.css#L7) [examples/demo/styles/theme.css L6](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/styles/theme.css#L6) [tools/render-gate.mjs L101](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/render-gate.mjs#L101) [tools/render-gate.mjs L117](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/render-gate.mjs#L117) [tools/deck-lint.mjs L895](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/deck-lint.mjs#L895) [tools/deck-lint.mjs L320](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/deck-lint.mjs#L320) [tools/deck-lint.mjs L338](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/deck-lint.mjs#L338) [README.md L93](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/README.md#L93)

### Opaque controls distinguish readable and low-contrast text

A high-contrast solid foreground passes, and a low-contrast solid foreground produces a body-text finding with the target threshold.

The public linter and rendered CLI both passed #222222 at 13.998:1 and both exited 1 for #92908b at 2.806:1. The rendered report identified slide 1, the text ‘Body text’, size 16, ratio 2.81 and required ratio 4.5. Both runs reached the expected slide through tools/slidev-nav.mjs:57.

Expected behavior comes from skills/slide-maker/ACCEPTANCE_CHECKLIST.md:104. tools/deck-lint.test.mjs:54 also names the independently known 21:1 black-on-white and 1:1 equal-color endpoints.

Keep the mathematical endpoint assertions and the browser check on the actual DOM. The browser sees inherited text, resolved styles and text size.

History comparison — known replay of the November 26 retained-good-tests entry for tools/deck-lint.test.mjs:54. This sample also exercised the public exits and the rendered paragraph.

Evidence classification — witnessed, positive control.

[skills/slide-maker/ACCEPTANCE_CHECKLIST.md L104](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/skills/slide-maker/ACCEPTANCE_CHECKLIST.md#L104) [tools/deck-lint.test.mjs L54](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/deck-lint.test.mjs#L54) [tools/slidev-nav.mjs L57](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/slidev-nav.mjs#L57)

## Executed checks

**Baseline** — 13 passed, 0 failed, exit 0. Unmodified demo PASS, reported 13.2:1 for body text, exit 0.

```text
From the audit root run python3 evidence/public/slide-maker/palette-controls.py. In its isolated copy it runs npm test and npm run lint -- <absolute examples/demo>.
```

**Control** — #222222 passed both (0/0). #92908b failed both (1/1). The rendered check reported the 16px paragraph at 2.81:1 against a 4.5:1 minimum.

```text
palette-controls.py cases opaque-charcoal and opaque-low-contrast run npm run lint -- <demo copy> and node tools/render-gate.mjs <html fixture> --json <report> --shots <directory>.
```

**Fault** — Both exited 0. Lint reported 18.5:1. The rendered report listed slide 1 and no violations. Pixels gave 2.806:1, identical to the rejected opaque control.

```text
palette-controls.py case translucent-low-contrast runs the same two public commands with foreground #00000066.
```

**Allowed** — Lint exited 1 with a 1.7:1 error. The browser exited 0. The swatch pixels and measured 13.998:1 matched #222222 exactly.

```text
palette-controls.py case allowed-opaque-short runs the same two public commands with the equivalent charcoal spelling #222f.
```

## Invariant owner and independent checks

Deck authors can edit the CSS tokens directly, and Slidev or theme CSS supplies the final element style. At each checker’s input, preserve all four color channels and composite the foreground against a known opaque background before deriving luminance. Keep the numerical endpoints and independent rendered checks for the actual element, font size, cascade and viewport. These witnesses cover a single opaque background.

## Proposed pull requests

### Create · Measure effective body-text contrast in the static and rendered gates

Correct the hexadecimal color reader in deck-lint and the computed foreground calculation in render-gate. Accept both charcoal spellings, reject both low-contrast spellings on the demo background and retain the rendered finding’s slide, text, ratio and threshold.

Verified open PR #18 changes GitHub Actions versions in five workflows, and #15 changes Ruff workflow triggers. Neither edits the color readers, assertions or deck fixtures.

## Limits

- Local Node was 24.22.3 versus CI’s 22. Browser controls used system Chromium 156, cached Playwright 1.62.1 versus lockfile 1.58.2, and matching pngjs 7.0.0. They ran the unmodified checker on local route-shaped HTML. The full Slidev browser build, mobile workflow, screenshot-audit and other evaluation tiers were outside the sample.
- The two low-contrast colors are local fixture changes. The present evidence does not identify the cause of the hosted rendered failures or a low-contrast slide in the shipped gallery.

## Tooling observation

For visual checkers, compare differently encoded CSS values that paint the same pixels. A solid swatch with the text’s inherited color provided an independent contrast oracle for both public checkers without anti-aliased glyph sampling.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/README.md) | `9ee859ee796aa034d5066a4fd2dd1a7bd853573e` |
| [.github/workflows/verify.yml](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/.github/workflows/verify.yml) | `6a6daa6396d722cc1dfcb2abb7f60bacda75de0c` |
| [.github/workflows/rendered-gate.yml](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/.github/workflows/rendered-gate.yml) | `2ffd061849a2d979f6eb67ea8c1cee728b6a96f3` |
| [package.json](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/package.json) | `cedd5e9177b1e2f218e2a4cde1ec4ef0b480aa42` |
| [package-lock.json](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/package-lock.json) | `335e15cf3d9e3aed62cb93fb42bbca736cf9994d` |
| [skills/slide-maker/ACCEPTANCE_CHECKLIST.md](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/skills/slide-maker/ACCEPTANCE_CHECKLIST.md) | `8a5569fcf2e41a4e3887e5b30254047c2c653687` |
| [tools/deck-lint.mjs](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/deck-lint.mjs) | `71df9f2c274d383bfa54d4de88e886aa6bbbcfec` |
| [tools/deck-lint.test.mjs](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/deck-lint.test.mjs) | `25217555e496bc979d3bfbc2c255556932b4fa23` |
| [tools/gate-check.mjs](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/gate-check.mjs) | `f70aa0e560795b38f40e3ac8045229276898bf57` |
| [tools/render-gate.mjs](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/render-gate.mjs) | `279e9a75b33cd3ebc5bea70c6cd65d421a64c258` |
| [tools/slidev-nav.mjs](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/tools/slidev-nav.mjs) | `ca9b054b6107773ca3de5074da4ff876dbd1752e` |
| [examples/demo/slides.md](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/slides.md) | `d95a3df5ae4cd292afc1357a29e03338ba513ee8` |
| [examples/demo/styles/tokens.css](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/styles/tokens.css) | `ab84e03a8f4fa83b4002c9b090da2e86de35addf` |
| [examples/demo/styles/theme.css](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/styles/theme.css) | `0ee68aa939ab5c67eabd53cec3d386855084d3f9` |
| [examples/demo/styles/index.css](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/styles/index.css) | `da5ac3cf00935bc96949e9f7ce254bac03597d0d` |
| [examples/demo/styles/transitions.css](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/styles/transitions.css) | `dfe632345cc217753026f84e8c8fb4e730b816f4` |
| [examples/demo/deck.spec.md](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/deck.spec.md) | `26cd010650daa753e54a21dafda39e3c365313ee` |
| [examples/demo/global-top.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/global-top.vue) | `16529ab12b72c597a16d77ee7d2b145011d5804a` |
| [examples/demo/global-bottom.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/global-bottom.vue) | `bf4f01b90d7d4e62dd2fe4ddca11823c845f77ae` |
| [examples/demo/setup/mermaid-renderer.ts](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/setup/mermaid-renderer.ts) | `4b99d780ea51b8f8b02accf137eeb822a907b494` |
| [examples/demo/setup/shortcuts.ts](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/setup/shortcuts.ts) | `4131596d623940c023ceb7061f77a3c9dc95b0d6` |
| [examples/demo/layouts/SplitInsight.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/layouts/SplitInsight.vue) | `c55d2e44faf6017d0fd10a9bedeab98f0e9feef5` |
| [examples/demo/components/AudienceQRCode.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/components/AudienceQRCode.vue) | `427436d3342f316fda5a957825bd9222486e9692` |
| [examples/demo/components/KeyboardHelp.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/components/KeyboardHelp.vue) | `d34a68d45bfa70141e991b955c93f32975cb00ba` |
| [examples/demo/components/MobileScrollView.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/components/MobileScrollView.vue) | `2fde2e1d0dca0fa078da3ddabd6d87ed3e518575` |
| [examples/demo/components/NavClock.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/components/NavClock.vue) | `0edaf9eaf7beaad246df826fe6065bc378f6d1ea` |
| [examples/demo/components/ProgressSegmentBar.vue](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/components/ProgressSegmentBar.vue) | `1602505b020a8d222e906a463ec6b268aa3ee5d6` |
| [examples/demo/composables/useHelp.ts](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/composables/useHelp.ts) | `60703eb4f25c09f190bb9501c007691cee6b26bc` |
| [examples/demo/composables/useSections.ts](https://github.com/adewale/slide-maker/blob/5bb2317cc2c7d928d107f74e414dffd7e43087cf/examples/demo/composables/useSections.ts) | `2be63f0f0bd98144bee843ca85818130f37680a1` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [palette-controls.py](../evidence/slide-maker/palette-controls.py) | `046ed2c33b346e0a265c87438f4ad6d4e79a6045c103ae37b92b5ac657a4b4b1` |
| [palette-results.json](../evidence/slide-maker/palette-results.json) | `605b965f1e38cb468bdc29ba7134617123e330bd9823dd41568cd4604ee77875` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, actions/configure-pages, actions/upload-pages-artifact, actions/deploy-pages, actions/setup-python, astral-sh/setup-uv - Update #1732592871](https://github.com/adewale/slide-maker/actions/runs/45819394119) | dynamic | success |
| [github_actions in /. - Update #1732592749](https://github.com/adewale/slide-maker/actions/runs/45819389582) | dynamic | success |
| [rendered-gate](https://github.com/adewale/slide-maker/actions/runs/45230397861) | schedule | failure |
| [github_actions in / for actions/checkout, actions/setup-node, actions/configure-pages, actions/upload-pages-artifact, actions/deploy-pages, actions/setup-python, astral-sh/setup-uv - Update #1716466195](https://github.com/adewale/slide-maker/actions/runs/44523619744) | dynamic | success |
| [github_actions in /. - Update #1716466104](https://github.com/adewale/slide-maker/actions/runs/44523614194) | dynamic | success |
| [rendered-gate](https://github.com/adewale/slide-maker/actions/runs/43894168605) | schedule | failure |
| [github_actions in / for actions/checkout, actions/setup-node, actions/configure-pages, actions/upload-pages-artifact, actions/deploy-pages, actions/setup-python, astral-sh/setup-uv - Update #1698318612](https://github.com/adewale/slide-maker/actions/runs/43217649379) | dynamic | success |
| [github_actions in /. - Update #1698318528](https://github.com/adewale/slide-maker/actions/runs/43217645556) | dynamic | success |
| [rendered-gate](https://github.com/adewale/slide-maker/actions/runs/42646846901) | schedule | failure |
| [github_actions in /. - Update #1683223244](https://github.com/adewale/slide-maker/actions/runs/42037933433) | dynamic | success |
| [github_actions in /. - Update #1683223215](https://github.com/adewale/slide-maker/actions/runs/42037930383) | dynamic | success |
| [verify](https://github.com/adewale/slide-maker/actions/runs/42037918600) | push | success |
| [Action pinning](https://github.com/adewale/slide-maker/actions/runs/42037918388) | push | success |
| [Deploy to GitHub Pages](https://github.com/adewale/slide-maker/actions/runs/42037918480) | push | success |
| [install-boundary](https://github.com/adewale/slide-maker/actions/runs/42037918595) | push | success |
| [Ruff](https://github.com/adewale/slide-maker/actions/runs/42037918445) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Flash-bang rule, AI-slop rubric, and a predictive eval/gate stack](https://github.com/adewale/slide-maker/pull/2) | `tools/render-gate.mjs` |
| [#14 Lesson 18 nav smoke per PR, deploy gated on verify, no swallowed navigation, executed recall](https://github.com/adewale/slide-maker/pull/14) | `tools/render-gate.mjs`, `tools/slidev-nav.mjs` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#18 Bump the github-actions group with 7 updates](https://github.com/adewale/slide-maker/pull/18) | 5 |
| [#15 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/slide-maker/pull/15) | 1 |
