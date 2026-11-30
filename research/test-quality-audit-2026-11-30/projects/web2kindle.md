# adewale/web2kindle

The pinned renderer preserved both pages of a local article. A scratch change that printed only page one still passed the project's type-and-bundle check. One offline regression at BrowserController.renderAndCache would catch that loss. The current build check independently rejected a mistyped KV option.

Frozen default branch `main` at [`1ffc9e48b362`](https://github.com/adewale/web2kindle/tree/1ffc9e48b3620ec3ef7d50169842369fdeec61c8).

## Reviewed scope

All 31 blobs in the non-archived, non-fork main tree were verified. The configured Worker entry and its cache-miss caller lead to the PDF renderer. The review sampled article content in the cached PDF, traced the extension and attachment paths, and inspected the starter ZIP. The live package has no behavioral test command. The ZIP contains two Hello World snapshots for its own starter Worker. Project links point upstream in README.md:51 and README.md:78. Merged local PR #1 and the exact-revision Worker build establish maintenance in this repository.

**Worker build and local validation** — package.json:9 runs tsc --noEmit && wrangler deploy --dry-run through npm run check. README.md:59 describes the scope. wrangler.json:8 selects src/index.ts.

Cloudflare's Workers Builds: web2kindle completed successfully at the frozen SHA on October 11. The cached API result contains zero exact-SHA Actions runs and zero recent main Actions runs. It does not disclose the external build steps. Locally, the documented check exited 0 on baseline, the truncated-PDF change and equivalent paper dimensions.

**Offline article-to-PDF control** — The audit harness invokes the exported BrowserController.renderAndCache, the method called by src/workflow.ts:22 on a cache miss. Real local Chromium prints the HTML fixture. Poppler reads the bytes captured at the controller's KV write.

The focused audit probe exited 0 on the frozen source, 1 on the first-page-only change, and 0 on equivalent dimensions. This is an audit control. The application does not currently enroll it.

**Packaged starter** — web2kindle-starter.zip contains a separate package with a vitest script. Its test/index.spec.ts lines 18 and 23 both expect Hello World! from its bundled src/index.ts line 3.

Inspected the archive without running it. The application package at package.json:5 and its source selection at tsconfig.json:45 do not invoke those examples.

## Findings and retained proof

### The build accepts a PDF containing only the article's first page

The PDF written for a requested article preserves readable content through the end of the article.

src/browser.ts:35 navigates the page, src/browser.ts:38 prints it and src/browser.ts:44 writes the bytes under the requested URL. Poppler found both the morning train reaching York and the evening train reaching Bath in the pinned two-page PDF. Adding pageRanges '1' in an isolated copy produced one readable page, lost the Bath sentence and passed npm run check. The content check failed with 'missing closing sentence from the rendered article'. Expressing Letter as 8.5 by 11 inches kept both sentences and passed.

Expected behavior comes from README.md:7 describes transforming a web article into an ebook. README.md:24 promises readable formatting and README.md:43 describes sending the formatted document. The offline article has independently chosen opening and closing sentences, separated by an explicit print page break.

Add a two-page article regression at the existing renderer entry point. Assert the fixture's text in the cached PDF. Allow equivalent layout options and PDF serialization. Keep the successful behavior in the frozen renderer.

History comparison — unmatched in reviewed history. November 23 PRs #1 and #2 and November 26 web2kindle-02 exercised cache key selection. The earlier renderer supplied known bytes. November 26 web2kindle-01 covered mail refusal and web2kindle-03 covered request logging. The November 29 'Checks and limits' section explicitly excluded PDF rendering. Those results do not cover pages lost while printing.

Evidence classification — witnessed, missed fault, positive control.

[src/browser.ts L35](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/browser.ts#L35) [src/browser.ts L38](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/browser.ts#L38) [src/browser.ts L44](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/browser.ts#L44) [README.md L7](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/README.md#L7) [README.md L24](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/README.md#L24) [README.md L43](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/README.md#L43)

### Retain the independent Worker type and bundle check

Changes to Worker code must type-check against the configured binding interfaces and bundle for the configured Worker.

The pinned package completed both check stages. Changing only the expirationTtl at src/browser.ts:45 from a number to the string 'one week' made npm run check exit 2. TypeScript reported TS2322 at the changed field. The original numeric value passed.

Expected behavior comes from README.md:59 documents both checks. package.json:9 runs them in sequence. worker-configuration.d.ts:4 declares ARTICLE_CACHE as a KVNamespace.

Keep npm run check and its documentation. Preserve its ability to reject invalid Worker binding arguments alongside the proposed runtime assertion.

History comparison — no finding. November 23 merged PR #1 introduced the honest check after removing scaffold expectations from the app. The November 26 'retained_checks' section kept its type and bundle coverage.

Evidence classification — retained, positive control.

[worker-configuration.d.ts L4](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/worker-configuration.d.ts#L4) [src/browser.ts L45](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/browser.ts#L45) [package.json L9](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/package.json#L9) [README.md L59](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/README.md#L59)

## Executed checks

**Baseline** — Both processes exited 0. Chrome 156.0.8078.79 and Poppler produced and decoded two 612 by 792 point pages. The opening and closing sentences were present.

```text
From the audit root: python3 evidence/public/web2kindle/replay.py sources/web2kindle /tmp/web2kindle-assessment-7mty_s85/node_modules. The baseline runs npm run check and node evidence/public/web2kindle/render.cjs (absolute harness path) from the fresh project copy.
```

**Fault** — npm run check exited 0. The renderer probe exited 1 for the missing closing sentence. Poppler decoded one page with the opening sentence intact.

```text
The same replay's first-page-only fault runs npm run check and node render.cjs against the same HTML after adding pageRanges '1' to the PDF options in scratch.
```

**Allowed** — Both processes exited 0. Poppler decoded the same two sentences on two 612 by 792 point pages.

```text
The same replay's equivalent dimensions case runs npm run check and node render.cjs with width 8.5in and height 11in in place of the Letter format name.
```

**Control** — The check exited 2 at src/browser.ts:45 with TS2322, string is not assignable to number. The replay verified the expected outcomes and restored the scratch source.

```text
The same replay's wrong KV option type case changes only expirationTtl to a string and runs npm run check.
```

## Invariant owner and independent checks

BrowserController.renderAndCache owns the print options and publishes the browser's returned bytes. A typed KV option already excludes a string lifetime. A byte buffer or PDF type can still contain a readable first page with the rest missing. Checking semantic content after the write supplies the independent proof. The cache-key decision in src/workflow.ts:16 and downstream attachment delivery have different owners.

## Proposed pull requests

### Create · Check that a rendered article retains its last page

Add one repeatable offline renderer test with a short two-page article and independently expected text from each end. Read the cached PDF through a PDF reader. A first-page preview setting should fail, and equivalent page dimensions should pass. Use the existing renderer entry and keep the separate Worker build.

No open PRs in the frozen inventory. Merged #1 replaced the root scaffold, and closed #2's cache-key fix landed through #1. Neither change added a renderer-content regression.

## Limits

- The harness exercises the existing connected-browser branch with the locked Puppeteer package, a local Chromium process and a two-page localhost fixture intercepted in-process. The KV write is an in-memory recorder and an existing alarm is supplied. Remote browser acquisition, Durable Object and KV service semantics, and arbitrary web layouts are outside this control.
- The extension UI, extension packaging, live article retrieval, email delivery and Kindle rendering were unexecuted. The external Workers Builds check reports a conclusion without individual command logs in the frozen receipt.

## Tooling observation

A recursive tree can hide a test suite inside a starter ZIP. Checking the archive's own package command and Worker distinguished its two valid Hello World assertions from the active application's test inventory.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/README.md) | `da9c8846d11397d4708eedd77270e15c11fd8b62` |
| [package.json](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/package.json) | `3b8d872306dac58b5ce0f8843593b87d563c5ae7` |
| [package-lock.json](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/package-lock.json) | `e88d1475893fc07f3f1d1a7a86cc2b48ab5cad04` |
| [tsconfig.json](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/tsconfig.json) | `33bdb791ab94bb71abae486ee875b99103835f56` |
| [wrangler.json](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/wrangler.json) | `6097ff41a882f01083171e83898b64445007d617` |
| [worker-configuration.d.ts](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/worker-configuration.d.ts) | `2aa8e824fc3d9959819589bb76aaceb013fa2dfa` |
| [src/index.ts](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/index.ts) | `5d962554565dde6a6e4ef8f43446090ebd814b0f` |
| [src/workflow.ts](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/workflow.ts) | `d54d8f6491198dc0c6022676b0ab43d0dadd8bfd` |
| [src/browser.ts](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/browser.ts) | `d3685e6347a1030336aaf5aa1a3a39e6e60ef33a` |
| [src/email.ts](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/email.ts) | `796a7b1f87175d65b1867b97cdb16bd5b2e6f686` |
| [src/types.d.ts](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/types.d.ts) | `5a93170c04c5aa930d802fc5e5235d552b555e5b` |
| [public/manifest.json](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/manifest.json) | `065d58ab1e73a6d30815bf03c44f641afb91dbd1` |
| [public/extension.html](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/extension.html) | `16f05024bd515eaf4fd5b5c40e729db008f0f754` |
| [public/extension.js](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/extension.js) | `b73f15027121380304b6a67f530d379be2de8956` |
| [extension.sh](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/extension.sh) | `887e4c8e2680d9e4aa58fee5a01e14a7b418c146` |
| [web2kindle-starter.zip](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/web2kindle-starter.zip) | `b0b90bb96e73cf9bee1ec47060e18cfeeb568bb4` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [observed.log](../evidence/web2kindle/observed.log) | `fb4620ed9b09e795bc8ed30a6717a9b1b009f2ab928e399866f4b51331e9fbd1` |
| [render.cjs](../evidence/web2kindle/render.cjs) | `a55c3f124866c87996ca93881bad1419a205c74508301e8a00b40b51515d4259` |
| [replay.py](../evidence/web2kindle/replay.py) | `8e6a5ad50af69060e440c2e567d234c378f532271e79a7f126654f315ffa6b05` |

1 check-run records share the frozen commit. The recent Actions sample contains no independent default-branch run at that commit.
