# adewale/rayner

Rayner accepts a page at each published size limit and rejects the next byte. Its focused budget test catches a removed gzip check, but it also passes when a unit conversion makes both limits too strict and rejects valid pages.

Frozen default branch `main` at [`f8afc79d3060`](https://github.com/adewale/rayner/tree/f8afc79d3060ad88ad40bb713dfe55a784bec242).

## Reviewed scope

The frozen tree has 1,748 blobs and 324 files ending in .test.ts. The ordinary npm test globs select 171 root test files, 30 browser files and 95 authored-scene files. This review sampled the portable HTML size gate, its focused assertion, its build-receipt caller and the separate catalog measurement. Local execution used one named native test plus four independent boundary cases.

**Portable-page budget test** — package.json:9 includes test/page-budget.test.ts. The full CI check selects the root tests at .github/workflows/ci.yml:133. The scheduled properties job selects the same files at .github/workflows/properties.yml:64.

At the frozen revision, push CI run 46150598104 skipped the full check. Scheduled properties run 46269091671 succeeded November 29. The local Node 24.22.3 run of the named page-budget test passed.

**Built catalog and startup timing** — .github/workflows/ci.yml:162 builds the catalog and .github/workflows/ci.yml:163 runs check:budgets. tools/repo/page-budgets.ts:23 selects four pages, verifies built inputs and receipt hashes, then measures startup in Chromium.

The catalog job was skipped in frozen push run 46150598104. The receipt inventory supplies no earlier catalog job result. The local audit did not build or time the catalog.

## Findings and retained proof

### The page-size test accepts a binary-to-decimal unit error

A complete HTML document may occupy 1,572,864 raw bytes or 460,800 gzip bytes when the other measure also fits. One additional byte on either measure must fail the build.

test/page-budget.test.ts:10 derives the raw rejection input from PAGE_BUDGET. Its compressed fixture at test/page-budget.test.ts:11 lies well above both the documented and decimal limits. In an isolated copy, changing both multipliers in tools/lib/page-budget.ts:3 from 1,024 to 1,000 left the named test green. An independent probe then saw the gate wrongly refuse an exact-limit raw page (1,572,864 raw, 1,609 gzip) and an exact-limit gzip page (611,744 raw, 460,800 gzip). All four boundary cases passed on the clean source.

Expected behavior comes from The public page reference gives 1.5 MiB and 450 KiB and describes what happens when a page exceeds either limit at docs/REFERENCE.md:989. README.md:279 repeats those values.

Extend the existing test with expectations taken from the public units, including acceptance at the limits. Keep its UTF-8 case and the under-raw-limit, over-gzip fixture at test/page-budget.test.ts:14. Removing only the gzip comparison made that existing assertion fail.

History comparison — unmatched in reviewed history. The November 26 rayner-01, rayner-02 and rayner-03 findings concern live-oracle enrollment, rendered contrast and prose-only CI. The November 29 state review covered retrying a teaching-step trace.

Evidence classification — witnessed, missed fault.

[test/page-budget.test.ts L10](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/test/page-budget.test.ts#L10) [test/page-budget.test.ts L11](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/test/page-budget.test.ts#L11) [tools/lib/page-budget.ts L3](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/tools/lib/page-budget.ts#L3) [docs/REFERENCE.md L989](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/docs/REFERENCE.md#L989) [README.md L279](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/README.md#L279)

## Executed checks

**Baseline** — Native 1/1 and independent 4/4, both exit 0. The gate accepted 1,572,864 raw and 460,800 gzip bytes, rejected 1,572,865 and 460,801 respectively, and returned the measured raw and gzip lengths for accepted pages.

```text
From the audit root, python3 evidence/public/rayner/compare.py baseline. It runs node --test --test-reporter=spec --test-name-pattern='page budgets count' test/page-budget.test.ts and node --test --test-reporter=spec documented-limits.test.mjs in a clean temporary copy.
```

**Fault** — Native 1/1, exit 0. Independent 2/4, exit 1. Both valid endpoints failed because the limits moved to 1,536,000 raw and 450,000 gzip bytes.

```text
From the audit root, python3 evidence/public/rayner/compare.py decimal-kilobytes, using the same two Node commands with decimal multipliers in the policy constants.
```

**Control** — Native 0/1 and independent 3/4, both exit 1. Each reported a missing expected exception for a compressed excess while raw size was within budget.

```text
From the audit root, python3 evidence/public/rayner/compare.py dropped-compressed-check, removing only the gzip comparison.
```

**Allowed** — Native 1/1 and independent 4/4, both exit 0. The helper preserved both reported byte counts and both boundaries.

```text
From the audit root, python3 evidence/public/rayner/compare.py equivalent-UTF8-measurement, measuring raw bytes with TextEncoder.
```

## Invariant owner and independent checks

tools/lib/page-budget.ts:6 owns both measurements and validates the final HTML string. The builder calls it while constructing the receipt at tools/lib/explain-build.ts:176, before writing the page at tools/lib/explain-build.ts:189. A single policy owner already excludes over-budget documents on this path. The catalog's hash check at tools/repo/page-budgets.ts:28 and browser timing at tools/repo/page-budgets.ts:37 cover distinct artifact and startup failures.

## Proposed pull requests

### Create · Test portable pages at the documented raw and gzip limits

Extend the page-budget unit test using published numeric limits. Exercise acceptance at each ceiling and rejection one byte above, keeping the other measure in range. A units change must fail this test and a byte-equivalent measurement refactor must pass. The build already satisfies these examples.

Verified open PR #100 changes rendered contrast and diagram-capture provenance in five files. Draft #36 covers video export, pacing and filmstrip review and touches the reference manual among its 62 files. Neither changes the size-policy owner or its focused test.

## Limits

- The local checks reach the same pageSize function that the builder uses. They do not bundle a scene or exercise receipt writing, catalog timing, browser rendering, cross-platform compatibility, package installation or publication.
- The fault result establishes what the named native assertion misses. The full suite was not rerun against the altered copies.

## Tooling observation

For a published limit measured in two ways, test each endpoint with the other measurement demonstrably in range. Here the independent endpoint fixtures distinguished a wrong unit conversion from a missing comparison, faults the existing test treated differently.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [test/AGENTS.md](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/test/AGENTS.md) | `ab2135d978b91b374469f38df3f2c5cd9d9aa281` |
| [README.md](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/README.md) | `eb564165135166eee6b3b8e00d2775b6a1a7b294` |
| [docs/REFERENCE.md](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/docs/REFERENCE.md) | `6aff007e1024e3c778a4bb735ab833751aa72ca5` |
| [docs/TESTING.md](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/docs/TESTING.md) | `9c12a24b370f3643f2c895ac3b5192c8f5135627` |
| [package.json](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/package.json) | `40ea0b953a3fd7217b87f86459c0c6ed563afd46` |
| [.github/workflows/ci.yml](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/.github/workflows/ci.yml) | `9a36e55d7aa172428c61c0c4b088c5afa2420308` |
| [.github/workflows/properties.yml](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/.github/workflows/properties.yml) | `4bc3a021aebab429e987d344e1b61d0f8367c52d` |
| [test/page-budget.test.ts](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/test/page-budget.test.ts) | `e21268059c14b361a1ed4d656802d080d5ee091f` |
| [test/page-size.test.ts](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/test/page-size.test.ts) | `e8b4b832456429b01c9c66e94e249dd2d4e3795e` |
| [tools/lib/page-budget.ts](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/tools/lib/page-budget.ts) | `7d6f61876312a81e2c56b16cff8696b6b1956b26` |
| [tools/lib/explain-build.ts](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/tools/lib/explain-build.ts) | `26f7715ffe0e32b4e050f2214e6cd362da1c2c46` |
| [tools/repo/page-budgets.ts](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/tools/repo/page-budgets.ts) | `09d4937eb0ceeac9c78ebe9e7ce8554854906a00` |
| [app/embed-snapshots.ts](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/app/embed-snapshots.ts) | `e2982be7e9e1ad380074d14697da17020ae8226e` |
| [app/embed-snapshot-codec.ts](https://github.com/adewale/rayner/blob/f8afc79d3060ad88ad40bb713dfe55a784bec242/app/embed-snapshot-codec.ts) | `8df904248be1916e3ff88216da765ee30710817f` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [compare.py](../evidence/rayner/compare.py) | `9ef80f2fea37d725cd4112ed2fb6ebaa20d7228b7d8e9ec98b2760d1f73b459b` |
| [documented-limits.test.mjs](../evidence/rayner/documented-limits.test.mjs) | `40ea3f0e9bbbb2b39acbb6992b7296e01881b19eabd0b018a7079403e17638c3` |
| [results.log](../evidence/rayner/results.log) | `454c08b314c2ff42c6aea956af5f189f1c062f3e5a5fb7a054f84923c716cc5d` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [properties](https://github.com/adewale/rayner/actions/runs/46269091671) | schedule | success |
| [Action pinning](https://github.com/adewale/rayner/actions/runs/46150598158) | push | success |
| [ci](https://github.com/adewale/rayner/actions/runs/46150598104) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#100 Verify rendered contrast and diagram use without freezing source hashes](https://github.com/adewale/rayner/pull/100) | 5 |
| [#36 0.3: video export, pacing and filmstrip review](https://github.com/adewale/rayner/pull/36) | 62 |
