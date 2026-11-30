# adewale/yaket

The public highlighter inserts a closing marker between a letter and its accent in an ordinary decomposed word. Its current overlap fixture also accepts removal of longer-phrase precedence. In the extractor, sampled tests catch an inclusive dedup threshold but accept trimming the candidate list before deduplication.

Frozen default branch `main` at [`0d9d7ea29bb3`](https://github.com/adewale/yaket/tree/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37).

## Reviewed scope

126 tracked blobs, including 40 test/*.test.ts files. Sampled public highlight output, extractor deduplication and the neighboring candidate-construction checks. Nine checked-in Vitest files ran locally (51 cases), including both checked-in golden documents and the reference, options and hook suites. The Worker highlighter assertion was read separately.

**Node API, ranking and golden fixtures** — package.json:56 invokes vitest run. vitest.config.ts:5 selects test/**/*.test.ts. The main push, PR and manual verify job runs npm run verify at .github/workflows/ci.yml:19.

Exact main push 42038129162 on 2026-11-05: verify succeeded (job 127281520498). The November 26 branch runs were Dependabot. Local Node v24.22.3 and locked Vitest 4.1.11 passed all 51 selected baseline tests.

**Separate runtime and parity tiers** — package.json:57 selects the Cloudflare configuration. package.json:58 selects four parity files, and .github/workflows/ci.yml:38 requires the live reference. Mutation is manual at .github/workflows/ci.yml:57.

On the same pinned push, verify (which includes Cloudflare) and python-parity (127281521140) succeeded. cli-coverage (127281521153) also reported success. Mutation (127281523315) was skipped as configured. These tiers were not rerun locally.

## Findings and retained proof

### Highlighting can split a decomposed accented word

Only a whole matched word gets markers. Surviving source text keeps its original code points.

src/highlight.ts:38 treats letters and decimal digits as word characters. A combining acute accent ends the match, and src/highlight.ts:67 inserts the marker before that accent. In ‘cafe, cafés, cafe\u0301s.’ with keyword ‘cafe’, the ordinary standalone word was marked correctly, the precomposed plural stayed intact, and the decomposed plural became ‘<mark>cafe</mark>\u0301s’. The platform segmenter kept that entire plural together. Matching the complete decomposed word preserved its spelling.

Expected behavior comes from README.md:348 uses the public highlighter, docs/api-reference.md:175 describes wrapping extracted keywords, and test/highlight.test.ts:22 explicitly excludes substrings inside larger words. The input fixture and the platform's French word segmenter independently identify the complete words.

Correct the matcher’s word boundary and retain source offsets. A disposable repair that includes Unicode marks in both boundary checks passed all ten primary highlighter, docs and supplemental cases.

History comparison — unmatched in reviewed history — November 26 yaket-01 through -03 concerned the installed CLI, CLI coverage and a French ranking oracle. November 29 covered reuse of a stopword generator. November 27 R02/merged PR #1 addressed equivalent similarity changes and extractor boundaries; PR #2 concerned Unicode extraction parity.

Evidence classification — witnessed, product behavior.

[test/highlight.test.ts L22](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/highlight.test.ts#L22) [docs/api-reference.md L175](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/docs/api-reference.md#L175) [src/highlight.ts L38](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/highlight.ts#L38) [src/highlight.ts L67](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/highlight.ts#L67) [README.md L348](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/README.md#L348)

### The longer-phrase test supplies both keywords in the desired order

An overlapping longer phrase wins even when the caller lists its shorter prefix first.

The longer phrase appears first at test/highlight.test.ts:9. Removing the priority sort at src/highlight.ts:81 kept all seven highlighter/docs tests green. The reversed fixture then marked only ‘Google Cloud’ in ‘Google Cloud Platform’. The unmodified implementation and an equivalent comparator both marked the full phrase. test/docs-sync.test.ts:52 checks matched tokens and test/cloudflare-runtime.test.ts:11 supplies only one keyword.

Expected behavior comes from test/highlight.test.ts:6 names the precedence rule and provides the exact expected markers at line 11. Reversing the array preserves the supplied keywords and the text.

Give the existing literal-output case the shorter keyword first. Keep the docs and Worker checks for their public integration paths.

History comparison — unmatched in reviewed history — the November 26 yaket-03 French parity case concerned rank ties. November 27 R02/PR #1 left equivalent similarity optimizations alone; removing this ordering changes visible text.

Evidence classification — witnessed, missed fault.

[test/cloudflare-runtime.test.ts L11](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/cloudflare-runtime.test.ts#L11) [test/highlight.test.ts L6](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/highlight.test.ts#L6) [test/highlight.test.ts L9](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/highlight.test.ts#L9) [test/docs-sync.test.ts L52](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/docs-sync.test.ts#L52) [src/highlight.ts L81](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/highlight.ts#L81)

### The top-limit fixture accepts truncation before deduplication

After a near duplicate is suppressed, the extractor continues down the ranked candidate list until it has filled top results or exhausted the list.

test/dedup-boundaries.test.ts:97 asserts only a length of two for its fixture. Pre-slicing scoredCandidateDetails to top at src/KeywordExtractor.ts:167 passed all six tests in that file and 31 more across the golden, reference, hook and scoring files. With the public scorer ordering ‘orchid, orchids, cedar’, top=2 returned [orchid, cedar] on the clean source and [orchid] after pre-slicing. The actual Levenshtein implementation handled the comparisons.

Expected behavior comes from test/dedup-boundaries.test.ts:93 names post-dedup truncation and docs/audits/mutation-testing-2026-04-26.md:69 records that contract. docs/api-reference.md:73 permits the public scorer hook used to fix candidate order. The strings ‘orchid’ and ‘orchids’ differ by one insertion, giving Levenshtein similarity 6/7, above 0.8.

Replace the named length-only case with a fixture that must skip a duplicate and refill from the third candidate. Assert both result identities and order.

History comparison — related mechanism — November 27 R02/PR #1 distinguished equivalent survivors from public threshold/default faults and included the post-dedup limit claim. PR #4 strengthened ordered survivors for a different threshold fixture. This control isolates filling the final top slot after suppression; the earlier reviewed controls addressed different comparisons.

Evidence classification — witnessed, missed fault.

[docs/audits/mutation-testing-2026-04-26.md L69](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/docs/audits/mutation-testing-2026-04-26.md#L69) [test/dedup-boundaries.test.ts L93](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/dedup-boundaries.test.ts#L93) [test/dedup-boundaries.test.ts L97](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/dedup-boundaries.test.ts#L97) [src/KeywordExtractor.ts L167](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/KeywordExtractor.ts#L167) [docs/api-reference.md L73](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/docs/api-reference.md#L73)

### The public equality-at-threshold assertion detects a changed comparison

A pair whose similarity equals dedupLim survives. A comparison strictly above the limit suppresses the lower-ranked candidate.

With > changed to >= at src/KeywordExtractor.ts:171, the existing assertion at test/dedup-boundaries.test.ts:55 failed on one survivor versus seven. The other five cases remained green. The neighboring check at test/dedup-boundaries.test.ts:75 retains the above-threshold observation.

Expected behavior comes from docs/audits/mutation-testing-2026-04-26.md:69 states the strict rule. test/dedup-boundaries.test.ts:36 sets both similarity and threshold to the same literal and line 54 uses the no-dedup result as a separate reference for the surviving words.

Keep the public result comparison. No helper exports or mutation-score threshold are needed to preserve it.

History comparison — known replay — November 27 R02/merged PR #1 distinguished contract-equivalent cache/algorithm changes from this observable dedup boundary. The scratch result independently confirms the existing keeper.

Evidence classification — retained, positive control.

[docs/audits/mutation-testing-2026-04-26.md L69](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/docs/audits/mutation-testing-2026-04-26.md#L69) [test/dedup-boundaries.test.ts L36](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/dedup-boundaries.test.ts#L36) [test/dedup-boundaries.test.ts L55](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/dedup-boundaries.test.ts#L55) [test/dedup-boundaries.test.ts L75](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/dedup-boundaries.test.ts#L75) [src/KeywordExtractor.ts L171](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/KeywordExtractor.ts#L171)

## Executed checks

**Baseline** — Exit 0, nine files and 51 tests passed. The dependency versions copied into the disposable directory were checked against the frozen lockfile.

```text
From the audit root, python3 evidence/public/yaket/replay.py /tmp/yaketaudit-pjzszay6/source/node_modules; phase unmodified-native runs npm test -- with the nine named files recorded in the receipt.
```

**Control** — Clean implementation exited 1 with only the decomposed-plural case failing. The reversed input order and full decomposed match both passed. Repair exited 0, ten tests passed.

```text
replay.py, unmodified-probes and combining-mark-repair; npm test -- test/highlighting-probe.test.ts, then that file with test/highlight.test.ts and test/docs-sync.test.ts after the scratch boundary repair.
```

**Fault** — Existing tests exited 0, 7/7 passed. The reversed-order check exited 1 on the prematurely closed marker.

```text
replay.py, priority-removed-native and priority-removed-short-first; npm test -- test/highlight.test.ts test/docs-sync.test.ts, then npm test -- test/highlighting-probe.test.ts -t 'shorter keyword first'.
```

**Allowed** — Both runs exited 0. All seven checked-in cases and the selected short-first case passed.

```text
replay.py, equivalent-comparator-native and equivalent-comparator-short-first; same commands with a comparator that returns the first nonzero ordering difference.
```

**Baseline** — Exit 0, returned orchid and cedar in that order.

```text
replay.py, unmodified-cap; npm test -- test/dedup-cap-probe.test.ts.
```

**Fault** — Six native boundary tests and 31 sibling tests passed (both exit 0). The supplemental test exited 1 when cedar disappeared.

```text
replay.py, premature-cap-native, premature-cap-siblings and premature-cap-probe; npm test -- test/dedup-boundaries.test.ts, then the four sibling files, then test/dedup-cap-probe.test.ts.
```

**Control** — Exit 1 with the equality-at-threshold assertion failing on one result versus seven. Five tests passed.

```text
replay.py, dedup-equality-fault; npm test -- test/dedup-boundaries.test.ts after substituting >= for >.
```

## Invariant owner and independent checks

DataCore.tryBuildCandidate owns the indexed-term lookup and yields null for no matching terms (src/DataCore.ts:109). Direct public construction separately rejects an empty or all-null input (src/ComposedWord.ts:25). Keep the null, exception and partial-term assertions at test/candidate-construction.test.ts:13, which cover distinct public calls. These guarantees apply at creation. parseYakeOptions rejects invalid numeric limits at src/config.ts:82; a valid number still needs the public output checks for equality and refill. TextHighlighter owns span selection at src/highlight.ts:49. Its string and keyword input types cannot establish whole-word boundaries or overlap precedence.

## Proposed pull requests

### Create · Keep combining accents inside words and verify longest-phrase highlighting

The same TextHighlighter owner controls both returned spans. Accept the decomposed-word source-preservation regression and the short-first phrase case alongside the existing case, punctuation, formatting and documentation checks.

The sole open PR #7 at verified head 526d1eab36ca000852d39bf08131ced42159a9dc updates checkout, setup-node and setup-python in the CI, Pages and release workflow files. All three changed paths were available. It changes neither the matcher nor its tests.

### Create · Verify that deduplication refills the requested result count

Strengthen the existing top-limit case in test/dedup-boundaries.test.ts. Use the public ranking hook and real similarity function. Require both surviving keywords when the second-ranked candidate duplicates the first. Preserve the existing strict-threshold proof.

The sole open PR #7 at verified head 526d1eab36ca000852d39bf08131ced42159a9dc updates checkout, setup-node and setup-python in the CI, Pages and release workflow files. All three changed paths were available. It changes neither the extractor nor the boundary fixtures.

## Limits

- The default suite, Worker runtime, Python parity, release and CLI tiers were not executed locally. The unchanged Worker assertion was inspected. No whole-suite fault-survival claim follows from the selected native files.
- The Unicode control covers a decomposed Latin accent inside a word and exact source preservation. No language-wide segmentation or cross-normalization equivalence claim was tested.

## Tooling observation

Reordering an existing pair and placing a duplicate in a constrained prefix distinguished input fixtures that already satisfy the named rule from fixtures that require the owner to enforce it. Running sibling reference and golden cases established how far the second missed fault traveled.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/.github/workflows/ci.yml) | `f7b26ea764b6be92708fc260fb6b288586c3fbfb` |
| [CONTRIBUTING.md](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/CONTRIBUTING.md) | `923d26bb50a38c9fca98bcf4e90a5c1bb59a8dca` |
| [README.md](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/README.md) | `71ef3f4791c9f4436ad609362f9661dd67cf5a16` |
| [docs/api-reference.md](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/docs/api-reference.md) | `134911e731091a3cf7e9caa0f17418b51e4ca998` |
| [docs/audits/mutation-testing-2026-04-26.md](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/docs/audits/mutation-testing-2026-04-26.md) | `ecc954795ea9880f8e797306e951586e7d92192e` |
| [docs/correctness-by-construction-spec.md](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/docs/correctness-by-construction-spec.md) | `5f0786b5a656ed28a08643a9a2836e6bc269d9fc` |
| [package.json](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/package.json) | `619f8188add5e8618db9c0e4eb0b2f5496e18b93` |
| [package-lock.json](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/package-lock.json) | `041008bc79d9c59f382ed941b3c077fa049a93a0` |
| [vitest.config.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/vitest.config.ts) | `8b5840acac7af00022dc5e1797e1ee64c69c745d` |
| [src/index.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/index.ts) | `c29f6125f5d0cf429874903acd0205127378a9d3` |
| [src/highlight.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/highlight.ts) | `9869d1ea3d6e1dec0983a4669b673d65ae295979` |
| [src/KeywordExtractor.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/KeywordExtractor.ts) | `0715c89c311456bc62df3600c154b254ad464925` |
| [src/similarity.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/similarity.ts) | `841b81b1cca83dfe1b99dac2c58e2e2db879aa76` |
| [src/config.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/config.ts) | `3e2242dff5a653cd04b3a8520f20075672e511a8` |
| [src/DataCore.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/DataCore.ts) | `d38ee69e3c346a7995f36c2b4cc907daa6f3788a` |
| [src/ComposedWord.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/src/ComposedWord.ts) | `7de14fbae7d6df56664308a15032faad13edc64b` |
| [test/highlight.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/highlight.test.ts) | `d6b5f7aec2f4e10cb81d9a89ef591f11740b27e3` |
| [test/docs-sync.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/docs-sync.test.ts) | `a2293dbdef56fd6a1ce521fd9555a8d2131e6df8` |
| [test/cloudflare-runtime.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/cloudflare-runtime.test.ts) | `29f0e9f563f741fbc820bcf2c8890b10a6dd46d0` |
| [test/dedup-boundaries.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/dedup-boundaries.test.ts) | `e3a05612da8590079f0d52901ec7c78800989cb7` |
| [test/candidate-construction.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/candidate-construction.test.ts) | `8f6574720ef3ada8e566d3d26c3a82dcbdc5de82` |
| [test/candidate-ordering.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/candidate-ordering.test.ts) | `eddda04a6907b127fd69b3f4080e53c935e1f133` |
| [test/golden-fixtures.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/golden-fixtures.test.ts) | `0c1c01c8f8d15f2a7c6ff98382f7065d13bcde84` |
| [test/reference.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/reference.test.ts) | `72b2be27296fc63119e1a534523f7a4c462681ce` |
| [test/keyword-extractor-hooks.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/keyword-extractor-hooks.test.ts) | `e6ea97f5eb57f01401693dda494c7445483fe128` |
| [test/options-and-scoring.test.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/options-and-scoring.test.ts) | `ee1b15f01b5e8c2bcb4735a0956cb88edb5ad700` |
| [test/fixtures/reference.ts](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/fixtures/reference.ts) | `6cb959a100d68aae8627f6bf41757ff94d1382a1` |
| [test/fixtures/input/kaggle-excerpt.txt](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/fixtures/input/kaggle-excerpt.txt) | `b7bcdebdf87161c12eec7074457f970effede75f` |
| [test/fixtures/input/newsletter-chunk.txt](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/fixtures/input/newsletter-chunk.txt) | `4f66deb1926f2a9e1f8ddb1a53bf744277ff6764` |
| [test/fixtures/expected/kaggle-excerpt.json](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/fixtures/expected/kaggle-excerpt.json) | `e10266af94a357ff4dd94bc228e36a968fc3f062` |
| [test/fixtures/expected/newsletter-chunk.json](https://github.com/adewale/yaket/blob/0d9d7ea29bb318e4420baa1f2f1cc600425e1e37/test/fixtures/expected/newsletter-chunk.json) | `31b32317b2efcb5c82340caeb4e38161722501c4` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [dedup-cap-probe.test.ts](../evidence/yaket/dedup-cap-probe.test.ts) | `eab74133610e2e4a4e6621660b79bbad2a42da9b5a9d3e20c41c37d365f28a38` |
| [highlighting-probe.test.ts](../evidence/yaket/highlighting-probe.test.ts) | `0647e94db8632d07a8b1573d20a314c1f3eeba8fe53eab8e233a15068f981d72` |
| [observed.json](../evidence/yaket/observed.json) | `8097682a12cef5aa22c2bceaeb32aa3e07575f03010085156ae0890ccbd68e18` |
| [replay.py](../evidence/yaket/replay.py) | `352585a1d788bcca1aea98ce2beea1db645e90ef3c6888362ce566414ab03016` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, actions/setup-python - Update #1732561249](https://github.com/adewale/yaket/actions/runs/45816611177) | dynamic | success |
| [github_actions in /. - Update #1732561137](https://github.com/adewale/yaket/actions/runs/45816607334) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/setup-python - Update #1716438925](https://github.com/adewale/yaket/actions/runs/44520858186) | dynamic | success |
| [github_actions in /. - Update #1716438800](https://github.com/adewale/yaket/actions/runs/44520854531) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/setup-python - Update #1698289195](https://github.com/adewale/yaket/actions/runs/43214894235) | dynamic | success |
| [github_actions in /. - Update #1698289065](https://github.com/adewale/yaket/actions/runs/43214889640) | dynamic | success |
| [github_actions in /. - Update #1683226234](https://github.com/adewale/yaket/actions/runs/42038142940) | dynamic | success |
| [github_actions in /. - Update #1683226107](https://github.com/adewale/yaket/actions/runs/42038139099) | dynamic | success |
| [Pages](https://github.com/adewale/yaket/actions/runs/42038129273) | push | success |
| [CI](https://github.com/adewale/yaket/actions/runs/42038129162) | push | success |
| [Action pinning](https://github.com/adewale/yaket/actions/runs/42038129230) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Yaket 0.6: multilingual parity, alias removal, and pluggable internals](https://github.com/adewale/yaket/pull/1) | `test/dedup-boundaries.test.ts` |
| [#4 Test audit: fix stale demo output, replace vacuous and source-text tests](https://github.com/adewale/yaket/pull/4) | `test/docs-sync.test.ts`, `test/dedup-boundaries.test.ts` |
| [#5 chore: patch tooling and migrate the existing Workers test plugin](https://github.com/adewale/yaket/pull/5) | `test/cloudflare-runtime.test.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#7 Bump the github-actions group with 3 updates](https://github.com/adewale/yaket/pull/7) | 3 |
