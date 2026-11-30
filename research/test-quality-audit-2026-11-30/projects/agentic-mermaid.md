# adewale/agentic-mermaid

The Sankey parser rejects an invalid flow weight but omits the starting row promised to authors. All 21 parser tests passed with that omission and with an incorrect ending-row diagnostic. An existing test did detect an independent change that erased indentation inside a quoted label.

Frozen default branch `main` at [`9069a4a54702`](https://github.com/adewale/agentic-mermaid/tree/9069a4a54702e2a6e22d24f622bd7fc567eccaf2).

## Reviewed scope

The frozen tree contains 3,635 tracked blobs, including 661 paths ending in .test.ts. The canonical unit runner selects 609 such files under src/__tests__ plus four evaluation files. The sample follows malformed numeric weights and literal multiline CSV labels through the Sankey parser, then inspects their typed, SVG and terminal consumers. Local execution covers the whole parser test file and four audit-owned fixture cases.

**Sankey parser unit tests** — bun test --timeout 30000 src/__tests__/sankey-parser.test.ts. Full-scope push and pull-request jobs run bun run test -- --shard=<n>/3 --parallel=2. See .github/workflows/ci.yml:142, .github/workflows/ci.yml:181 and scripts/ci/unit-test-files.ts:5.

All three unit shards succeeded on the frozen SHA in main push run 46296450468. Locally, Bun 1.4.4 ran the 21-test owner file with the pinned test preload and matching versions of its three dependencies.

**Sankey API and renderer integration** — The same unit selection includes src/__tests__/agent-sankey.test.ts:113, src/__tests__/sankey-identity.test.ts:97 and src/__tests__/sankey-integration.test.ts:56. These exercise opaque source preservation, malformed-value rejection, column-count line reporting, and rendering failures.

Inspected these assertions. The three exact-SHA unit jobs succeeded, as did the browser E2E and independent semantic jobs. The latest cached main workflow, 46379973191, was a skipped deployment on this SHA. The local replay ran only the family parser.

## Findings and retained proof

### Malformed Sankey weights omit the starting row of the CSV record

A numeric typo or a weight beyond the finite range must identify the starting physical row of the rejected record. Two flows may share the same endpoints, and a quoted label can span multiple lines.

src/sankey/parser.ts:77 captures the starting row before assembling a multiline record. The errors at src/sankey/parser.ts:120 and src/sankey/parser.ts:124 report the endpoints and token but drop that row. With two flows from the same source to Homes, the second starts on row 5 and ends on row 6. Both 1O (letter O) and 1e999 were rejected without a parser-owned location. src/__tests__/sankey-parser.test.ts:100 checks reasons and accepted values. The generated public check at src/__tests__/agent-sankey.test.ts:113 also checks opaque preservation and rejection, while src/__tests__/sankey-identity.test.ts:97 tests row numbers for a different failure, the wrong column count. All 21 local owner tests passed with row 6 substituted. The independent location check failed for both tokens and passed for row 5.

Expected behavior comes from docs/design/families/sankey.md:47 permits multiline CSV and docs/design/families/sankey.md:51 promises finite numbers and the starting line for malformed rows. src/sankey/types.ts:39 explicitly preserves duplicate flows.

Repair the two numeric rejection branches at the parser, and extend the existing numeric test with a multiline record. Assert the semantic location and offending token. Retain the opaque-source property and the public renderer’s column-count check.

History comparison — unmatched in reviewed history — The three November 27 larger-suite repairs changed editor-plan graders. The separate dual-skill project sampled font setup, batch dispatch, source-byte preservation, CLI continuation and output handling, rollback geometry, and CSS token contracts. PR #623 and the seven November 29 native repairs concerned capture, routing, cache ownership and enrollment. Earlier Mermaid PRs #344, #369 and #429 checked valid Sankey CSV meaning, parse/export preservation or exact weights. None of the reviewed earlier evidence recorded the malformed-weight row-location assertion. The November 26 findings agentic-mermaid-01, -02 and -03 concern coverage fonts, editor grading and PNG equivalence. The November 29 section “A cherry-pick can block valid GitGraph edits” concerns a separate mutation. Neither review reported Sankey numeric source locations.

Evidence classification — witnessed, product behavior, missed fault.

[src/__tests__/sankey-identity.test.ts L97](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/sankey-identity.test.ts#L97) [src/__tests__/sankey-parser.test.ts L100](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/sankey-parser.test.ts#L100) [src/__tests__/agent-sankey.test.ts L113](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/agent-sankey.test.ts#L113) [docs/design/families/sankey.md L47](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/docs/design/families/sankey.md#L47) [docs/design/families/sankey.md L51](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/docs/design/families/sankey.md#L51) [src/sankey/parser.ts L77](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/parser.ts#L77) [src/sankey/parser.ts L120](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/parser.ts#L120) [src/sankey/parser.ts L124](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/parser.ts#L124) [src/sankey/types.ts L39](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/types.ts#L39)

### The physical-line CSV test catches a meaningful change to an authored label

Line breaks and indentation inside a quoted CSV field are label content. Trimming the outside of a field is allowed.

src/__tests__/sankey-parser.test.ts:17 compares three full parsed link objects, including the two spaces before “last”. Replacing carriage-return removal in src/sankey/parser.ts:102 with trim() produced one specific failure out of 21. The independent allowed cases accepted the same label over LF and CRLF, preserved both authored flows, and returned weights 2 and 1000.

Expected behavior comes from docs/design/families/sankey.md:47 documents quoted multiline fields and trimming after decoding. The explicit author-written label in src/__tests__/sankey-parser.test.ts:15 distinguishes internal spaces from surrounding whitespace.

Retain the explicit label-content and ordered-link assertions. They detect a user-visible change even when graph connectivity and weight remain correct.

History comparison — no finding — The separate November 27 writer fault normalized untouched mixed line endings. This check preserves indentation inside a decoded CSV value. They address different ownership and observable data. The earlier PNG byte-contract correction also remains in force. Positive preservation evidence for Sankey label content. The November 26 retain decisions covered unrelated images, fonts, browser downloads and layout geometry.

Evidence classification — retained, positive control.

[src/__tests__/sankey-parser.test.ts L15](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/sankey-parser.test.ts#L15) [src/__tests__/sankey-parser.test.ts L17](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/sankey-parser.test.ts#L17) [docs/design/families/sankey.md L47](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/docs/design/families/sankey.md#L47) [src/sankey/parser.ts L102](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/parser.ts#L102)

## Executed checks

**Baseline** — Exit 0. All 21 native tests passed with 36 assertions.

```text
From the audit root, python3 evidence/public/agentic-mermaid/replay.py. Phase “pinned native owner file” runs bun test --timeout 30000 src/__tests__/sankey-parser.test.ts in a verified temporary copy.
```

**Control** — Exit 1. Both assertions failed. Both errors named the invalid token and endpoints. Neither named the row or supplied a parser-owned line field.

```text
Same replay, “pinned documented numeric diagnostics”. bun test --timeout 30000 --test-name-pattern 'diagnostic identifies' row.test.ts exercises 1O and 1e999.
```

**Allowed** — Exit 0. The LF/1e3 and CRLF/1000. alternatives both yielded the literal multiline source label and the two expected weights in authored order.

```text
Same replay, “allowed notation and line endings on pinned code”. bun test --timeout 30000 --test-name-pattern 'accepted value' row.test.ts.
```

**Control** — Exit 0. All 25 cases passed. Both rejected tokens identified row 5.

```text
Same replay, “row-sensitive control on a scratch repair”. Supply the already captured rowNumber in both numeric diagnostics and run bun test --timeout 30000 src/__tests__/sankey-parser.test.ts row.test.ts.
```

**Fault** — The 21 native tests exited 0. Both independent location assertions exited 1 because the errors named row 6. This distinguishes a wrong location from simple absence.

```text
Same replay, “last row substituted for starting row”. Use i + 1 after CSV assembly. Run the native parser file and the two diagnostic cases separately.
```

**Fault** — Exit 1. The physical-line source test lost the two spaces before “last”, with 20 neighboring tests passing.

```text
Same replay, “continuation trim, existing owner file”. Start from the pinned parser and trim each continued CSV line, then run bun test --timeout 30000 src/__tests__/sankey-parser.test.ts.
```

## Invariant owner and independent checks

parseSankeyDiagram owns recognition of the weight and the physical starting row before lines are combined. Construct both numeric diagnostics there with that same position. src/agent/sankey-body.ts:43 admits a typed body only after parsing and invariant checks, and src/agent/sankey-body.ts:141 checks numeric updates independently. An invalid source may still be preserved as opaque text. Keep the lossless-source, render-rejection and authored-whitespace tests at their respective boundaries.

## Proposed pull requests

### Create · Report the starting CSV row for invalid Sankey flow weights

The Sankey parser already tracks the needed position. Exercise the two numeric failure paths using a single multiline fixture with repeated endpoints. A row-6 diagnostic must fail for a record starting on row 5, and the legal decimal and exponential spellings must still parse.

Reviewed #635’s description and changed paths. Its frozen head 1e02ed57 adjusts label spacing in Sankey layout, the renderer and integration test files, and the layout documentation. The parser and parser test blobs match main. #634 concerns Radar/Railroad and #605 concerns PNG comparison. Frozen-head scope is retained in pr635-scope.json. Closing read at 12:29 UTC: #635 had advanced to 08a4b4a3. The Sankey parser, its source-record helper and its parser test still have the same Git blobs as frozen main.

## Limits

- The local trials exercise the family parser called at src/svg-family-hooks/sankey.ts:18 and src/ascii/sankey.ts:44. The full renderer, CLI, browser, and generated property suite were not run locally, so this report makes no transport-specific claim about the final shape of every diagnostic.
- The corpus and broader diagram families were outside this sample. Exact-SHA CI receipts give job-level verdicts. Fault sensitivity was measured locally for the selected tests.

## Tooling observation

For source-location contracts, put a multiline record after an earlier flow with identical endpoints. Checking the starting row, ending row and missing-location control separately caught both an existing omission and a plausible incorrect repair.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/.github/workflows/ci.yml) | `4e7d5b9137c189b9cfb4c699840ea20a2ed1d479` |
| [AGENTS.md](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/AGENTS.md) | `f572bd025643c8836da68d5230b3d4982b05a206` |
| [CLAUDE.md](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/CLAUDE.md) | `c1eef706bc69e2a42b389c0314f3db98d977f124` |
| [bun.lock](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/bun.lock) | `61d70ef86352a479a5129297e1c9e72c7d8da0c9` |
| [bunfig.toml](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/bunfig.toml) | `b454a05e34d060b3d78e14ec2e1ac1372b15475e` |
| [docs/design/families/sankey.md](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/docs/design/families/sankey.md) | `69d5c20de81a2987a8d5fcc58f00e3cf514005ed` |
| [docs/testing-strategy.md](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/docs/testing-strategy.md) | `870835135db30ffe3e2b1a0168c9d4c1e0d7fc8a` |
| [package.json](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/package.json) | `f4721a6396999e2aa115af5e839cda2b7f14ec43` |
| [scripts/ci/run-unit-tests.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/scripts/ci/run-unit-tests.ts) | `5fc292dae41fbe156831c18e62bb94d6e1ebfb50` |
| [scripts/ci/unit-test-files.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/scripts/ci/unit-test-files.ts) | `7c4e225c7c71f2887c5455482209adf7b785a0df` |
| [src/__tests__/agent-sankey.test.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/agent-sankey.test.ts) | `ad2edc9a7a5b0a9350be2bd080253131a5daac34` |
| [src/__tests__/fc-seed.preload.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/fc-seed.preload.ts) | `3e1487aad0a855838ceca36cefaf4ca34906b0b4` |
| [src/__tests__/sankey-identity.test.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/sankey-identity.test.ts) | `8aaed0ae8b5e608500a69fbdefe7211ba44c88e5` |
| [src/__tests__/sankey-integration.test.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/sankey-integration.test.ts) | `abae2983d0bd63704e6808fffd9cd121b522baca` |
| [src/__tests__/sankey-parser.test.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/__tests__/sankey-parser.test.ts) | `b637a099d92b4072aa6d8e7bcee03c531f74d9df` |
| [src/agent/sankey-body.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/agent/sankey-body.ts) | `6291099e96e0d58fdabf231cb314309e9fd95043` |
| [src/ascii/sankey.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/ascii/sankey.ts) | `4be7e4f9fd198d9755aa1cd8444d4b0e6b207d12` |
| [src/browser-lazy/families/sankey.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/browser-lazy/families/sankey.ts) | `e98e1cb225119fde21822794eae632d53e8dc383` |
| [src/render-error-diagnostic.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/render-error-diagnostic.ts) | `873dc88d01bba5395884e458b934a1231592d423` |
| [src/sankey/parser.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/parser.ts) | `12217f954b5b50e61c7a178fe434946a3a918df7` |
| [src/sankey/source.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/source.ts) | `c7546dd2b0430f2246c92a292b7d3034575d6a91` |
| [src/sankey/types.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/sankey/types.ts) | `869176408a500efb6a7644f162c80622a8169221` |
| [src/shared/accessibility-directives.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/shared/accessibility-directives.ts) | `aced3190d7b631d3e71cb5e5cf15acafb23883e3` |
| [src/shared/grammar-text.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/shared/grammar-text.ts) | `28b7c8904afcb313933f30c9984e286fe140b9fe` |
| [src/shared/mermaid-entities.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/shared/mermaid-entities.ts) | `dcf062492d84e2e5179548d31d3e74de5288ad23` |
| [src/shared/parser-observation.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/shared/parser-observation.ts) | `626fcf7aa2fe2586cf234ccf23b1ac9a655d7e7e` |
| [src/shared/syntax-error.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/shared/syntax-error.ts) | `b7a9e101c36059dfa608de4f4a28fe0c6c34dc1d` |
| [src/svg-family-hooks/sankey.ts](https://github.com/adewale/agentic-mermaid/blob/9069a4a54702e2a6e22d24f622bd7fc567eccaf2/src/svg-family-hooks/sankey.ts) | `461b37a3fc114da9f6785f70bbe4994a5b1af836` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [closing-owner-check.json](../evidence/agentic-mermaid/closing-owner-check.json) | `72ddf1b410b7007357cab467500949bac97859241c6e8463f5e985d88af2a37c` |
| [pr635-scope.json](../evidence/agentic-mermaid/pr635-scope.json) | `14fb040ccba03ca0302710364c804186d8b6430c13749a956fd1ad709d33f0fe` |
| [replay.log](../evidence/agentic-mermaid/replay.log) | `e535dc2c3d04ae027013204c940842f8c514d01f02c70d3d8efd0d42643f7b66` |
| [replay.py](../evidence/agentic-mermaid/replay.py) | `7b556ff92f4376b02f72e5b1b2133e4816e7f896b72a0ab6c85936a0d004fb5d` |
| [row.test.ts](../evidence/agentic-mermaid/row.test.ts) | `f274de4bea95db3a95862dd7c5ba23e83e04ffc40fec4f3cabd45ba1dcc3cfbe` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Deploy website to Cloudflare](https://github.com/adewale/agentic-mermaid/actions/runs/46379973191) | workflow_run | skipped |
| [Deploy website to Cloudflare](https://github.com/adewale/agentic-mermaid/actions/runs/46336249750) | workflow_run | skipped |
| [Deploy website to Cloudflare](https://github.com/adewale/agentic-mermaid/actions/runs/46326011939) | workflow_run | skipped |
| [Deploy website to Cloudflare](https://github.com/adewale/agentic-mermaid/actions/runs/46297683810) | workflow_run | success |
| [CI](https://github.com/adewale/agentic-mermaid/actions/runs/46296450468) | push | success |
| [Ruff](https://github.com/adewale/agentic-mermaid/actions/runs/46296450490) | push | success |
| [Action pinning](https://github.com/adewale/agentic-mermaid/actions/runs/46296450472) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#369 Converge five family parsers and strengthen meaning-preservation tests](https://github.com/adewale/agentic-mermaid/pull/369) | `src/__tests__/agent-sankey.test.ts` |
| [#429 Strengthen fast-check testing with Hegel guidance](https://github.com/adewale/agentic-mermaid/pull/429) | `src/__tests__/agent-sankey.test.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#635 Make each diagram family draw what its readers need, and widen the quality tools](https://github.com/adewale/agentic-mermaid/pull/635) | 352 |
| [#634 Expose ordered Radar entries and strict Railroad parsing](https://github.com/adewale/agentic-mermaid/pull/634) | 13 |
| [#605 Compare visual goldens by decoded pixels](https://github.com/adewale/agentic-mermaid/pull/605) | 3 |
