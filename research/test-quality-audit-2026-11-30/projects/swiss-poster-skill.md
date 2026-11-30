# adewale/swiss-poster-skill

The civic poster's rendered-text grader awarded 1/1 to an entire critical sentence displayed at 10 px. The same sentence failed at the same measured size when the paragraph specified its size directly. A 28 px wrapper around the 10 px text made the difference. All 10 existing rendered tests passed. One focused grader-and-regression PR is warranted.

Frozen default branch `main` at [`887cbec3078f`](https://github.com/adewale/swiss-poster-skill/tree/887cbec3078f86a688e81646934299618eb75225).

## Reviewed scope

The complete frozen tree contains 354 tracked files, including 51 under evals/. The shared benchmark has 59 cases and eight script graders. Only pos-rendered-critical-text-civic-notice is tagged as a pure rendered outcome. Inspected that assertion, the poster skill, the manual browser tests, the CI selection and its self-test runner. Ran the packaging check, both forms of the 26-row self-test runner and all ten rendered unittest methods. Four local static-poster layouts exercised the same body-size relation. Website behavior, generated posters and model judgments were outside this sample.

**CI packaging and text grader self-tests** — .github/workflows/install-boundary.yml:20 selects the package check and the --skip-chrome runner on main pushes and pull requests. It also validates and audits the manifest with skill-eval-harness 0.6.0 at line 29.

Exact-SHA main push job 127280866335 passed on November 5, run 42037941150. Exact-SHA lint 127280867426 and action-pin job 127280866110 also succeeded. Locally the install-boundary check passed and the CI self-test command reported 21 ok and five Chrome skips. The latest November 26 runs at the SHA were Dependabot jobs.

**Manual rendered outcomes** — evals/shared-harness.md:23 documents the full self-tests and evals/tests/test_rendered_poster_oracle.py. evals/shared-benchmark.json:2147 routes the civic assertion to rendered_poster_oracle.py at 840 × 1200 and uses process exit 0 for a pass.

The frozen CI job only selects the text mode. With the repository's browser hook supplying Chromium 156.0.8078.79 DOM and screenshots through Playwright, all 26 self-tests and all 10 unittest methods passed. The unadapted Chromium CLI returned infrastructure exit 3.

## Findings and retained proof

### A wrapper's font size can stand in for every letter of undersized critical copy

The rendered assertion must reject a critical body sentence whose only visible text is 10 px. That sentence must remain valid when the wrapper is 10 px and all visible text is set to a readable 28 px.

The self-test poster supplies one body sentence at evals/oracles/selftest/inputs/rendered-good.md:19. On a solid #111 panel with white lettering, the direct 10 px sentence failed only for 'body: font too small (10.0px)' (exit 1). Moving all the letters into one 10 px span under a 28 px paragraph scored 1/1 (exit 0). Chromium independently returned one 10 px text run with an 11 px line-range height in each case. At evals/oracles/rendered_poster_oracle.py:99, maxFontSize takes the largest size from the element and its descendants; line 308 applies the limit to that number. With the sizes reversed, the independent run was 28 px and the grader correctly passed. On the original light page, another check still rejected the small type for contrast.

Expected behavior comes from evals/shared-benchmark.json:2141 requires readable critical copy; line 2158 names the size check. test_small_body_text_fails at evals/tests/test_rendered_poster_oracle.py:89 independently identifies 10 px body text as a defect. swiss-poster/SKILL.md:44 calls for readable critical copy and line 52 explicitly permits a solid field behind it.

Measure the size of the visible text carrying the critical message. Add the paired nested-body examples alongside the existing flat body, and retain the independent contrast and occlusion checks.

History comparison — related mechanism. November 26 swiss-poster-skill-03 aggregated pixel contrast over a Flue support line. Swiss-poster-skill-01 concerned invisible glyphs on their own painted panel and -02 concerned an omitted civic CTA. The November 29 repeated-role finding associated pixels by role. Here there is one body element, one text run and visible white glyphs; the largest DOM font size supplies the wrong measurement. Historical PRs #18/#20 supplied the existing flat 10 px control.

Evidence classification — witnessed, missed fault.

[evals/oracles/selftest/inputs/rendered-good.md L19](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/inputs/rendered-good.md#L19) [evals/tests/test_rendered_poster_oracle.py L89](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/tests/test_rendered_poster_oracle.py#L89) [evals/oracles/rendered_poster_oracle.py L99](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/rendered_poster_oracle.py#L99) [evals/shared-benchmark.json L2141](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/shared-benchmark.json#L2141) [swiss-poster/SKILL.md L44](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/swiss-poster/SKILL.md#L44)

### Keep the direct size, contrast, occlusion and unavailable-browser checks

Small body text set directly on its paragraph should fail on that role for the size reason. Other visible text and browser setup failures have independent outcomes.

The 10 px direct panel control failed only for size; the ordinary 28 px poster and reverse-nested 28 px text passed. On the unmodified light backing the contrast check also detected the nested small text. The manual self-tests reported 26 ok, including the covered-title case and deliberate missing-browser case, and all ten rendered unittest methods passed.

Expected behavior comes from evals/tests/test_rendered_poster_oracle.py:55 asserts a specific reason on the affected role and excludes failures on other roles. evals/oracles/selftest/cases.json:34 declares the covered-title case, and line 36 requires a missing browser to report exit 3.

Keep the existing browser and role-specific controls beside the nested-size pair.

History comparison — known replay. Historical PR #18 incorporated #20's real-Chrome and insufficient-ink checks. The November 26 report's 'Retained evidence and scope' also retained the specific rendered diagnostics and unavailable-browser result.

Evidence classification — retained, positive control.

[evals/tests/test_rendered_poster_oracle.py L55](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/tests/test_rendered_poster_oracle.py#L55) [evals/oracles/selftest/cases.json L34](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/cases.json#L34)

## Executed checks

**Baseline** — Both exited 0. Package boundary clean; 21 ok, zero failures, zero unavailable, five Chrome cases skipped, zero coverage problems.

```text
From disposable copies of the pinned package, skill directory, scripts and evals files: python3 scripts/check_install_boundary.py; python3 evals/oracles/selftest/run_selftests.py --skip-chrome
```

**Control** — Pin's unadapted rendered_poster_oracle.py exited 3 on the checked-in good fixture because Chrome could not create a headless user-data directory. The driver preserved the child status. Scratch XDG directories produced a sandbox startup error; the documented local switch then reached the 30-second Chrome timeout.

```text
From audit root: python3 -B evidence/public/swiss-poster-skill/measure_type.py sources/swiss-poster-skill --native
```

**Baseline** — Exit 0 with 26 ok, zero failed, zero unavailable, zero skipped and zero coverage problems. The capture adapter uses the installed Chromium and blocks page resource requests.

```text
From isolated pinned source copies with SWISS_POSTER_CHROME pointing to evidence/public/swiss-poster-skill/capture_chrome.py: python3 evals/oracles/selftest/run_selftests.py
```

**Baseline** — Exit 0. Ran all 10 methods in 57.388 s. The unittest run printed ResourceWarnings for a screenshot reader.

```text
With the same capture adapter and isolated pinned source copies: python3 evals/tests/test_rendered_poster_oracle.py
```

**Fault** — At 840 × 1200, 28 px baseline scored 1/1 (exit 0). Direct 10 px scored 0/1 (exit 1) solely for font size. Nested 10 px under a 28 px parent scored 1/1 (exit 0). Browser measurements showed one 10 px text run, 11 px range, white on #111 for each defective version.

```text
From audit root: python3 -B evidence/public/swiss-poster-skill/measure_type.py sources/swiss-poster-skill --panel
```

**Allowed** — All body text rendered at 28 px on the 10 px paragraph. The measured range was 31 px high. Score 1/1, exit 0.

```text
Same --panel command, wrapper_10px_text_28px fixture
```

**Control** — Both 10 px versions on the source light page exited 1 for contrast. Only direct type also reported the size defect. The comparison held at the unit fixture's 700 weight and just below the 13 px body floor; every 28 px reverse-nested valid version exited 0.

```text
From audit root: python3 -B evidence/public/swiss-poster-skill/measure_type.py sources/swiss-poster-skill; repeat with --bold and with --bold --size 12
```

## Invariant owner and independent checks

HTML authors can legitimately style a wrapper and its text separately. The browser-side collector owns the measurement for each critical element at evals/oracles/rendered_poster_oracle.py:106. Derive the reading size from rendered, nonempty text runs and carry that evidence into the role verdict. A layout-only ancestor contributes no letters. Preserve the browser's independent bounding box, obstruction, pixel contrast and infrastructure checks.

## Proposed pull requests

### Create · Grade critical poster text at the size of its rendered text runs

Repair the size measurement in the rendered oracle and extend its existing Chrome tests. Require the direct and nested 10 px panel cases to fail for body size and the reversed 28 px text case to pass. Keep the other role and pixel outcomes intact.

No open PR owns this grader. Verified #22 changes only .github/workflows/ruff.yml to reduce duplicate runs. Verified #25 updates action references in the Ruff and install-boundary workflows. Both changed-file inventories are complete.

## Limits

- The direct Chromium CLI could not complete in this environment. The browser adapter loaded self-contained fixture HTML inline in Chromium 156; the oracle's own DOM instrumentation, Pillow analysis and verdict ran unchanged.
- The civic case has a separate qualitative judge at evals/shared-benchmark.json:2161. The witnessed pass applies to its script assertion. Model runs, withheld prompts and the qualitative verdict were outside execution scope.

## Tooling observation

Recording the individual failure reason mattered. Contrast rejected the first nested example even after the size diagnosis disappeared. The skill's supported solid reading field isolated the size criterion and exposed the incorrect public pass.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/README.md) | `dd63d203d709546f48d6433b042898284001e6f9` |
| [package.json](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/package.json) | `84742b0c86b2f5cee4a08ad259d2ff38632920f0` |
| [.github/workflows/install-boundary.yml](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/.github/workflows/install-boundary.yml) | `7fa9f29214aaa46616d1de913bfaf27e310f7039` |
| [.github/workflows/ruff.yml](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/.github/workflows/ruff.yml) | `1967997be4c6d3523d1fde093d2684286a56ddbd` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [scripts/check_install_boundary.py](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/scripts/check_install_boundary.py) | `901e676db0b45e53355a664b6e50999ab6309ee2` |
| [swiss-poster/SKILL.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/swiss-poster/SKILL.md) | `ad5f9d2cdfdc49ad15c836053e5695a7c4675770` |
| [evals/shared-harness.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/shared-harness.md) | `14f3c6de3cd3f2e13a62c923a6fff14d4415b2fb` |
| [evals/shared-benchmark.json](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/shared-benchmark.json) | `2ad02aea22dedceadf454f12d78730fef4e887bb` |
| [evals/oracles/rendered_poster_oracle.py](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/rendered_poster_oracle.py) | `a3ee7d495210f065b49d362f7659179642b24605` |
| [evals/tests/test_rendered_poster_oracle.py](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/tests/test_rendered_poster_oracle.py) | `2b841fec83b09cc21f35241ef97d7a759dcc2f71` |
| [evals/oracles/selftest/run_selftests.py](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/run_selftests.py) | `5d12176ec74ed202bb1791ad6d968863dc3d31ea` |
| [evals/oracles/selftest/cases.json](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/cases.json) | `6b48077008cac0adcdae63b18b87c34ee9eede1e` |
| [evals/oracles/selftest/inputs/rendered-good.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/inputs/rendered-good.md) | `ecf5172c9115b2af0b0d2b2a1493faa4019be568` |
| [evals/oracles/selftest/inputs/rendered-bad-title-covered.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/inputs/rendered-bad-title-covered.md) | `a84a9bd2e4e606bfd45a291627ee20634049d214` |
| [evals/oracles/selftest/inputs/rendered-bad-horizontal-overflow.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/inputs/rendered-bad-horizontal-overflow.md) | `fd36489807a85a72d82e7d4cd6251f4e39d67057` |
| [evals/oracles/flue_framework_oracle.py](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/flue_framework_oracle.py) | `c2670b816952cc6af3f48fbd34ab68b2e5c9e73f` |
| [evals/oracles/selftest/inputs/flue-poster-good.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/inputs/flue-poster-good.md) | `52e7d3b28a057a1ffb846964914e24222048595e` |
| [evals/oracles/selftest/inputs/flue-poster-bad-web-cta.md](https://github.com/adewale/swiss-poster-skill/blob/887cbec3078f86a688e81646934299618eb75225/evals/oracles/selftest/inputs/flue-poster-bad-web-cta.md) | `ffcdb4fc53660f8089be03b951b229dee476caeb` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [bold-weight.txt](../evidence/swiss-poster-skill/bold-weight.txt) | `43381ca8a4d94fad4b62d67eea8ddbcb5a0361de1e753f925f9c94d0ef419f59` |
| [capture_chrome.py](../evidence/swiss-poster-skill/capture_chrome.py) | `ac5572190350d30aa9f614c4d200e156e2de8f0b380f067e30844b3edc23c6bf` |
| [manual-selftests.txt](../evidence/swiss-poster-skill/manual-selftests.txt) | `63a1fe50f9e31c72d4f38f2c6ec605b6bc126ac78c6d024f9a173956617fa7a6` |
| [measure_type.py](../evidence/swiss-poster-skill/measure_type.py) | `241a6f38809650a83ec90d0c9c8298e00ddbc69128b2ae3e019928326bd3e462` |
| [native-checks.txt](../evidence/swiss-poster-skill/native-checks.txt) | `0f02a0870fb38926050570c172b41a1f55d35c37d7cf1b1dfdd915a4a91a86a1` |
| [native-render.txt](../evidence/swiss-poster-skill/native-render.txt) | `baeecedc71edbea7424a29cbf255699b8ac2248bb383e490c618c34e984d154c` |
| [quiet-field.txt](../evidence/swiss-poster-skill/quiet-field.txt) | `53be936d4ded1b7c67dff5ae56f920bc8c0454e82d82b331bc7e5c6323482ecd` |
| [regular-weight.txt](../evidence/swiss-poster-skill/regular-weight.txt) | `08a12d9cf520c3f1f88e981fb35151d9ac0a34f212389c390e62c5160ece776b` |
| [rendered-unit.txt](../evidence/swiss-poster-skill/rendered-unit.txt) | `a400ec3234975b16a7c6478a33623efcc444cedef75ee7ff745d7ca6c5ab78d2` |
| [size-boundary.txt](../evidence/swiss-poster-skill/size-boundary.txt) | `e79591acbbfe20ce8ee3ab88568226df986e5caec221d5125f42ec239a9dcd8a` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1732731380](https://github.com/adewale/swiss-poster-skill/actions/runs/45832095205) | dynamic | success |
| [github_actions in /. - Update #1732731282](https://github.com/adewale/swiss-poster-skill/actions/runs/45832092429) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1716588544](https://github.com/adewale/swiss-poster-skill/actions/runs/44536467724) | dynamic | success |
| [github_actions in /. - Update #1716588433](https://github.com/adewale/swiss-poster-skill/actions/runs/44536463750) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1698449432](https://github.com/adewale/swiss-poster-skill/actions/runs/43230177793) | dynamic | success |
| [github_actions in /. - Update #1698449318](https://github.com/adewale/swiss-poster-skill/actions/runs/43230174178) | dynamic | success |
| [github_actions in /. - Update #1683223449](https://github.com/adewale/swiss-poster-skill/actions/runs/42037959628) | dynamic | success |
| [github_actions in /. - Update #1683223404](https://github.com/adewale/swiss-poster-skill/actions/runs/42037954035) | dynamic | success |
| [Action pinning](https://github.com/adewale/swiss-poster-skill/actions/runs/42037941032) | push | success |
| [install-boundary](https://github.com/adewale/swiss-poster-skill/actions/runs/42037941150) | push | success |
| [Ruff](https://github.com/adewale/swiss-poster-skill/actions/runs/42037941174) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#15 Strengthen Swiss poster skill evidence and evals](https://github.com/adewale/swiss-poster-skill/pull/15) | `evals/oracles/rendered_poster_oracle.py` |
| [#18 Oracle self-tests, oracle classes, UNAVAILABLE on infra errors, and real-Chrome tests for the rendered poster oracle](https://github.com/adewale/swiss-poster-skill/pull/18) | `evals/oracles/rendered_poster_oracle.py` |
| [#20 Test audit: rendered poster oracle against real Chrome; fail invisible critical text](https://github.com/adewale/swiss-poster-skill/pull/20) | `evals/oracles/rendered_poster_oracle.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#25 Bump the github-actions group with 3 updates](https://github.com/adewale/swiss-poster-skill/pull/25) | 2 |
| [#22 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/swiss-poster-skill/pull/22) | 1 |
