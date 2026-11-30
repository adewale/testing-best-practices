# adewale/cfdoctor

cfdoctor’s link report correctly lists all six files citing the Workflow pricing page. All ten link tests still passed when the report discarded five of them. The existing ledger assertion caught the same loss when it occurred earlier, during citation extraction. Add one offline assertion on the written JSON report.

Frozen default branch `main` at [`81479eb06378`](https://github.com/adewale/cfdoctor/tree/81479eb06378ad685a6082abafbc0054cf9afec8).

## Reviewed scope

The complete tree has 495 tracked blobs and ten Python test modules under tests/. This review selected citation extraction and the JSON report from scripts/check_links.py. It ran the entire link-test module and used the checked-in default report inputs. The scanner, snapshot wrapper, benchmark, installation and release paths were outside the local sample.

**Python link tests and policy validation** — .github/workflows/ci.yml:33 runs npm test for pull requests and pushes to main. package.json:37 selects unittest discovery and scripts/check_links.py --validate-policy.

CI run 42411092187 and validation job 128519191922 passed on the exact SHA on November 7. It was also the latest CI push in the saved main history. Later Dependabot jobs ran independently. Locally the link module passed 10/10 and the policy command accepted 14 sources.

**Published JSON citation list** — scripts/check_links.py:353 exposes --json. The audit called main with --root and --json, using the real discovery, classification, aggregation and file writer and a fixed successful local HTTP transport.

The pinned report contained 503 unique URL rows. The selected URL had one request, one row and all six citing files. The npm test command selects policy validation rather than a live report run.

## Findings and retained proof

### A JSON report can lose five of six citing files while all link tests pass

Check each distinct URL once and include each distinct repository path that cites it in the emitted row’s files list. A repeated citation in the same file contributes one path.

tests/test_check_links.py:101 and tests/test_check_links.py:102 assert membership in the extractor’s result. The published row gets its files at scripts/check_links.py:392 and is serialized at scripts/check_links.py:429. A scratch edit to line 392 kept just the first source. The ten native tests passed and the report still had 503 URL rows. The selected row held only official-source-map.md, and the independent six-path check failed. Clean and repeated-citation inputs both produced the full six-path set.

Expected behavior comes from scripts/check_links.py:152 defines the URL-to-files mapping and scripts/check_links.py:407 uses those paths to show readers where a link is cited. The same Workflow pricing URL appears at evals/link-check-policy.json:16, research/web-refresh-2026-07-11.md:27, skills/cloudflare-doctor/references/official-source-map.md:97, skills/cloudflare-doctor/references/performance-and-reliability.md:124, skills/cloudflare-doctor/references/pricing-source-bundles.md:45 and skills/cloudflare-doctor/references/recommendation-provenance.md:141. The pricing-source table cites it twice on the same line.

Add a two-file fixture to the existing link tests. Cite the same URL twice in one file and once in the other, use a deterministic response, read the JSON written by main, and assert one row containing each path once. Compare membership without prescribing file order.

History comparison — unmatched in reviewed history. The November 23 catalogue’s merged PR #26 addressed policy expiry and CI selection, and merged PR #30 checked billing anchor drift. The November 26 finding cfdoctor-04 concerned command provenance in audit-judge execution receipts. The November 29 snapshot-hash finding had a separate publisher. None of these reviewed the citation files attached to a link-report row.

Evidence classification — witnessed, missed fault.

[skills/cloudflare-doctor/references/performance-and-reliability.md L124](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/performance-and-reliability.md#L124) [skills/cloudflare-doctor/references/recommendation-provenance.md L141](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/recommendation-provenance.md#L141) [skills/cloudflare-doctor/references/pricing-source-bundles.md L45](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/pricing-source-bundles.md#L45) [skills/cloudflare-doctor/references/official-source-map.md L97](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/official-source-map.md#L97) [research/web-refresh-2026-07-11.md L27](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/research/web-refresh-2026-07-11.md#L27) [evals/link-check-policy.json L16](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/evals/link-check-policy.json#L16) [tests/test_check_links.py L101](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/tests/test_check_links.py#L101) [tests/test_check_links.py L102](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/tests/test_check_links.py#L102) [scripts/check_links.py L152](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/scripts/check_links.py#L152) [scripts/check_links.py L407](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/scripts/check_links.py#L407) [scripts/check_links.py L392](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/scripts/check_links.py#L392) [scripts/check_links.py L429](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/scripts/check_links.py#L429)

### The ledger test catches dropped or shortened source paths during extraction

A URL cited in the incident ledger retains the ledger’s full repository-relative path even when other files also cite it.

Keeping just the first source during extraction at scripts/check_links.py:173 made test_ledger_only_url_is_extracted fail at line 102. The native assertion reported only war-story-scenario-checklist.md as the citing location. A basename-only control also failed that assertion. In both runs the other nine tests passed.

Expected behavior comes from The archive URL read from research/incident-claim-ledger.json:14 also appears in research/curated-serverless-horror-stories.md:12 and skills/cloudflare-doctor/references/war-story-scenario-checklist.md:26. tests/test_check_links.py:102 independently names the required ledger path.

Keep the exact ledger-path assertion alongside the report-level regression. It identifies an extraction error independently of file writing.

History comparison — no finding. November 23 PRs #26 and #30 changed other assertions in the same module. The November 26 retained-tests section covered detection evidence, the snapshot failure manifest and detector controls.

Evidence classification — retained, positive control.

[skills/cloudflare-doctor/references/war-story-scenario-checklist.md L26](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/war-story-scenario-checklist.md#L26) [research/curated-serverless-horror-stories.md L12](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/research/curated-serverless-horror-stories.md#L12) [research/incident-claim-ledger.json L14](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/research/incident-claim-ledger.json#L14) [tests/test_check_links.py L102](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/tests/test_check_links.py#L102) [scripts/check_links.py L173](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/scripts/check_links.py#L173)

## Executed checks

**Baseline** — Exit 0, reporting 14 current critical sources.

```text
From sources/cfdoctor: python3 -B scripts/check_links.py --validate-policy
```

**Baseline** — Exit 0. python3 -B -m unittest discover -s tests -p test_check_links.py -v passed 10/10. The report entry returned 0 and recorded one request, one selected row and six distinct citing files.

```text
From evidence/public/cfdoctor: python3 -B citation_report.py baseline
```

**Fault** — Audit exit 1. The native module passed 10/10 and main returned 0. The written row lost five paths while the report total stayed 503.

```text
From evidence/public/cfdoctor: python3 -B citation_report.py report-fault
```

**Control** — Exit 1. Dropping later files during extraction instead made the existing ledger-path assertion fail. Nine native tests passed. The audit report check independently observed one of six paths.

```text
From evidence/public/cfdoctor: python3 -B citation_report.py fault
```

**Allowed** — Exit 0. Appending another mention of the same URL to an existing citing file preserved its one row, six distinct paths and one request. All ten native tests passed.

```text
From evidence/public/cfdoctor: python3 -B citation_report.py allowed
```

**Control** — Exit 1. Replacing repository-relative path values with basenames failed the ledger assertion at tests/test_check_links.py:102. The other nine tests passed.

```text
From evidence/public/cfdoctor: python3 -B citation_report.py keeper-control
```

## Invariant owner and independent checks

extract_urls owns the URL-to-distinct-paths index at scripts/check_links.py:172. main owns the transfer of those paths into report rows at scripts/check_links.py:392. The existing mapping already supplies the complete value. A complete path set can still be shortened in a valid JSON array, so a reader-side assertion on the artifact earns its place. The transport result and the content-policy checks answer separate questions.

## Proposed pull requests

### Create · Test all citing paths in link-check JSON output

Extend tests/test_check_links.py with the small two-file reporting case. It should fail when report assembly keeps only the first citation, pass a repeated mention in one file and run offline in the existing unittest job. The pinned implementation already emits the expected output.

All nine frozen open PR path lists were verified and complete. PR #25 (7b8902a) touches the test file for its Cloudflare memory documentation survey. Its sole change there moves a policy-expiry test date. PR #37 (21e4bc8) updates official-source-map.md and the link policy for its D1 query result-size check, with neither the link-report writer nor its test module in the verified file list. No open PR changes scripts/check_links.py or asserts citation provenance in a written report.

## Limits

- The local runner used Python 3.12.14. Hosted CI selected Python 3.11. The complete npm test and benchmark jobs were not rerun locally.
- The offline transport always returned HTTP 200. These results cover report construction and source attribution, without evidence about current remote page health, redirects or billing facts.

## Tooling observation

Compare the same loss at extraction and at artifact publication. Here an assertion with a single expected path caught the extraction fault because its real fixture had three citing files, while the same loss one assignment later survived every test in the module.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/.github/workflows/ci.yml) | `6778ff91058fa39b57f9c76c210544645fdb82ab` |
| [package.json](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/package.json) | `92b6441ff519a096071a323e6d58772b3a52bc29` |
| [README.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/README.md) | `40ead408eeb9bf9d8e3d47bc78b4de88a25c9df7` |
| [scripts/check_links.py](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/scripts/check_links.py) | `50b755b176c8f3ce5aa9869baa600dd593e4d702` |
| [tests/test_check_links.py](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/tests/test_check_links.py) | `1e995e1921a6be727b4010e19910bfe417b31db9` |
| [evals/link-check-policy.json](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/evals/link-check-policy.json) | `4faf82e2abd249bdc9771b27263ff3c3cddd78dd` |
| [evals/fixtures/benchmark/workflow-billing/workflow-pricing.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/evals/fixtures/benchmark/workflow-billing/workflow-pricing.md) | `22c7d1014ec80dc6b3ed9f52a8e4378033b94638` |
| [evals/fixtures/benchmark/workflow-billing/workflow-retention.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/evals/fixtures/benchmark/workflow-billing/workflow-retention.md) | `7fcf3fe468d307838c5cfc7722f5130c7f87bce3` |
| [research/incident-claim-ledger.json](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/research/incident-claim-ledger.json) | `828d9149f24c13fe4f6832aa0988f67f9b91b9b5` |
| [research/curated-serverless-horror-stories.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/research/curated-serverless-horror-stories.md) | `951660eb626c2d437ffb05764329a3752bc47bac` |
| [research/web-refresh-2026-07-11.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/research/web-refresh-2026-07-11.md) | `b16ddd0f87b269622d1929e364cea556a9bc318b` |
| [skills/cloudflare-doctor/references/official-source-map.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/official-source-map.md) | `db3d0a85673545b3afc4d526557310dbe7f3ee36` |
| [skills/cloudflare-doctor/references/performance-and-reliability.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/performance-and-reliability.md) | `62f98e5c6d65dfd966b2a174c289e69c81d8b326` |
| [skills/cloudflare-doctor/references/pricing-source-bundles.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/pricing-source-bundles.md) | `3b020aa5b77a87e5323cd564cd2ea67ac616cfb3` |
| [skills/cloudflare-doctor/references/recommendation-provenance.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/recommendation-provenance.md) | `1982f5f5c242c6bd4edb0a0ad0c532882f64f20e` |
| [skills/cloudflare-doctor/references/war-story-scenario-checklist.md](https://github.com/adewale/cfdoctor/blob/81479eb06378ad685a6082abafbc0054cf9afec8/skills/cloudflare-doctor/references/war-story-scenario-checklist.md) | `200807e7ade0a7034975f2371d9f372772ecbcfa` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [allowed.txt](../evidence/cfdoctor/allowed.txt) | `9f692f52816ac023f1ad3487e063aa5636ddb0827f6d343700c110306094458c` |
| [baseline.txt](../evidence/cfdoctor/baseline.txt) | `e7f0c6ca2944f0395957645a219660c3a3c090fc0cd12186e11279bd9f143f29` |
| [citation_report.py](../evidence/cfdoctor/citation_report.py) | `60a4ec37124936fbef997ec1389123f938d1e61f4566d2975b9c876e27c9c30b` |
| [fault.txt](../evidence/cfdoctor/fault.txt) | `4b893aac9e7df6f3fa866c8faa5ad49ce72b9e6d41dc9f59f9c32af638a6df27` |
| [keeper-control.txt](../evidence/cfdoctor/keeper-control.txt) | `f6b9f5c6226ae165a1e80af45feea7b846abb1dd1d60bd8c248c5c50a60816c0` |
| [pr-25-link-test.json](../evidence/cfdoctor/pr-25-link-test.json) | `5e861853e9da870ea9ecdf783efb67331b73641cfdb78c7a8d7ea4c43b2891f4` |
| [report-fault.txt](../evidence/cfdoctor/report-fault.txt) | `ef6db83e0f3f5a6d1880532a0075952ffc408da2c304eeb5e05394f12018742f` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1732015111](https://github.com/adewale/cfdoctor/actions/runs/45772873718) | dynamic | success |
| [github_actions in /. - Update #1732015011](https://github.com/adewale/cfdoctor/actions/runs/45772870758) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1715985488](https://github.com/adewale/cfdoctor/actions/runs/44477055922) | dynamic | success |
| [github_actions in /. - Update #1715985406](https://github.com/adewale/cfdoctor/actions/runs/44477051840) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1697785265](https://github.com/adewale/cfdoctor/actions/runs/43172827205) | dynamic | success |
| [github_actions in /. - Update #1697785181](https://github.com/adewale/cfdoctor/actions/runs/43172824859) | dynamic | success |
| [Action pinning](https://github.com/adewale/cfdoctor/actions/runs/42411092181) | push | success |
| [CI](https://github.com/adewale/cfdoctor/actions/runs/42411092187) | push | success |
| [Ruff](https://github.com/adewale/cfdoctor/actions/runs/42411092216) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#26 Run npm test in CI, fail overdue evidence reviews, and add near-miss and detection-eval tests](https://github.com/adewale/cfdoctor/pull/26) | `tests/test_check_links.py` |
| [#30 Clarify Workflow billing and add regression evals](https://github.com/adewale/cfdoctor/pull/30) | `tests/test_check_links.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#34 Bump the github-actions group across 1 directory with 3 updates](https://github.com/adewale/cfdoctor/pull/34) | 2 |
| [#37 Detect D1 queries that can exceed the 50 MB result size limit](https://github.com/adewale/cfdoctor/pull/37) | 25 |
| [#31 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/cfdoctor/pull/31) | 1 |
| [#28 Clarify general Cloudflare cost-audit principles](https://github.com/adewale/cfdoctor/pull/28) | 9 |
| [#20 Add D1 rows-read cost coverage from the whatmedicaidpays incident](https://github.com/adewale/cfdoctor/pull/20) | 30 |
| [#22 Capture kentcdodds.com PR #890 D1 isolate-cache lessons](https://github.com/adewale/cfdoctor/pull/22) | 30 |
| [#25 Add Cloudflare memory-load documentation survey](https://github.com/adewale/cfdoctor/pull/25) | 61 |
| [#19 Add Containers runtime coverage and idle-window cost check](https://github.com/adewale/cfdoctor/pull/19) | 16 |
| [#16 Add 7 docs-grounded scanner checks + guidance from Orange Cloud Report review](https://github.com/adewale/cfdoctor/pull/16) | 35 |
