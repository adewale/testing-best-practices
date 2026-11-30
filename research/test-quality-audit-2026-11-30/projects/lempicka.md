# adewale/lempicka

The frozen Worker forwarded a multipart JPEG with the correct media type and all 59,155 bytes. All 15 existing Worker tests also passed when a scratch change mislabeled every multipart file as PNG. Separately, the default smoke command reported success with an undefined output URL after a response-field rename. The hermetic Worker test caught that same rename. Both findings concern the checks.

Frozen default branch `main` at [`d52cbffa061c`](https://github.com/adewale/lempicka/tree/d52cbffa061cc40247fc4cf18e4519fcd731cc19).

## Reviewed scope

The complete tree has 26 blobs, including ten JavaScript files under test/ and three JPEG fixtures. Selected the two documented npm entry points that exercise image transfer: the sole automated Worker suite and the one-request smoke command. Read the complete Worker, its suite and the smoke script, sampled the browser consumer, lockfile and one direct prompt comparison, and used the committed small JPEG. The other prompt experiments and model image quality were outside the sample.

**Hermetic Worker integration** — npm run test:worker selects node --test test/worker.test.js (package.json:11). The suite starts workerd with local KV and captures outbound Replicate traffic (test/worker.test.js:34).

All 15 tests in four suites passed locally with zero skips on Node 24.22.3, Miniflare 4.20260518.0 and workerd 1.20260518.1. The latter two match package-lock.json:1246 and package-lock.json:1371. No workflow file is in the frozen tree. The November 30 lookup returned zero exact-SHA checks, zero exact workflow runs and zero recent main-branch runs.

**Worker smoke** — npm test selects node test/test.js (package.json:10), which posts the committed JPEG to WORKER_URL or localhost (test/test.js:8).

Ran the exact npm command against a loopback instance of the frozen Worker with a local outbound provider fixture. The stock response supplied a usable URL and exited 0. Each invocation submitted one prediction to the fixture. No hosted receipt was returned.

**Prompt comparisons** — package.json:12 and package.json:13 name the direct Replicate and iteration-two commands. The sampled standalone comparison posts three prompt variants to Replicate (test/compare-prompts-v2.js:48 and test/compare-prompts-v2.js:105).

Source inspection only. README.md:205 documents billable provider calls. No hosted, deployment or image-quality result was available for this review.

## Findings and retained proof

### A constant PNG media type passes the multipart test

A multipart image supplied as image/jpeg must reach the prediction request as JPEG with its original bytes.

test/worker.test.js:100 provides one multipart format, PNG. The JPEG at test/worker.test.js:85 is already a JSON data URI and bypasses multipart conversion. Forcing image/png at src/index.js:69 left all 15 tests green. Through POST /transform, the added JPEG case saw image/jpeg on the stock Worker and image/png on the fault, with exactly 59,155 matching bytes in both. Only the MIME assertion failed. A renamed same-type upload also passed.

Expected behavior comes from README.md:114 documents multipart upload. src/index.js:62 reads the selected file's bytes, src/index.js:69 uses its declared media type and src/index.js:98 puts that data URI in image_input. The added control sets the part type independently and compares the decoded result with test/test-small.jpg, which has the JPEG file signature.

Extend the existing multipart coverage with a differently typed image. Assert the part's declared media type and decoded payload. Keep the current high-bit PNG case and the JSON forwarding case.

History comparison — related mechanism. Merged PR #2 introduced the high-bit PNG and Buffer-based oracle on this owner. It established multipart byte fidelity. Its single format does not distinguish forwarding the declared media type from always choosing PNG. The November 26 lempicka-01 through lempicka-04 and the November 29 preview and gallery sections concern different assertions.

Evidence classification — witnessed, missed fault.

[test/worker.test.js L100](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L100) [test/worker.test.js L85](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L85) [src/index.js L62](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L62) [src/index.js L69](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L69) [src/index.js L98](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L98) [README.md L114](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/README.md#L114)

### The smoke command reports success when the Worker omits the output URL

A successful smoke run must obtain an output URL usable for preview or download.

test/test.js:37 rejects an HTTP failure or explicit error, then test/test.js:43 prints result.output. Renaming only the Worker's public response field at src/index.js:151 from output to image produced HTTP 200 and 'Success! Output URL: undefined' with exit 0 from npm test. The local provider supplied a valid URL and was called exactly once. The existing Worker assertion at test/worker.test.js:91 failed on that same rename. A different valid fixture URL with a query string passed.

Expected behavior comes from README.md:114 describes the returned image URL and README.md:137 shows the output field. src/index.html:702 and src/index.html:704 set the preview and download link from it.

Require a usable output URL before declaring the smoke successful. Keep its separate HTTP/provider failure handling. Exercise the real smoke command with an ordinary output URL, a missing field and an upstream error.

History comparison — known replay. November 26 lempicka-02 witnessed the same omission using a local fixture returning HTTP 200 with an empty object. This run sent the real smoke request to a local Worker with a renamed response field and compared both commands on that fault. Merged PR #1 repaired exit status for HTTP or explicit errors. PR #2 retained the smoke alongside the Worker's response assertion. The direct prompt-runner portion of November 26 lempicka-02 was not rerun here.

Evidence classification — witnessed, missed fault.

[test/worker.test.js L91](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L91) [src/index.html L702](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.html#L702) [src/index.html L704](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.html#L704) [src/index.js L151](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L151) [test/test.js L37](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/test.js#L37) [test/test.js L43](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/test.js#L43) [README.md L114](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/README.md#L114) [README.md L137](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/README.md#L137)

### The PNG byte oracle detects binary corruption

Uploaded bytes must survive the multipart-to-data-URI conversion, including values above 0x7f and a zero byte.

Clearing the high bit during the Worker's byte conversion made the original selected PNG case exit 1. Its expected payload was iVBORwB/gMP/ and the observed payload was CVBORwB/AEN/. The declared image/png still matched.

Expected behavior comes from test/worker.test.js:103 supplies explicit bytes and test/worker.test.js:113 computes the independent expected base64 using Node Buffer. The Worker builds a binary string before invoking btoa at src/index.js:65.

Retain the byte-sensitive fixture when adding the JPEG media-type case.

History comparison — no finding. The November 23 catalogue for merged PR #2 describes this high-bit fixture and independent expected value. This review reran it against byte loss.

Evidence classification — retained, positive control.

[test/worker.test.js L103](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L103) [test/worker.test.js L113](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L113) [src/index.js L65](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L65)

### The Worker response assertion detects the rename the smoke accepts

The real transform route must expose the generated URL under the output field consumed by the browser.

The original 'sends the image to Replicate' case passed on the stock Worker, then exited 1 on the same public-field rename accepted by npm test. The assertion reported actual {image: ...} and expected {output: ...}.

Expected behavior comes from README.md:137 documents the success response. src/index.html:702 reads its field. test/worker.test.js:84 supplies an explicit upstream URL and test/worker.test.js:91 checks the parsed response.

Retain the hermetic runtime response check. The smoke needs its own output check because it can target a deployment running a different build.

History comparison — no finding. Merged PR #2 introduced the local Worker suite. November 26 lempicka-02 named its response assertion as independent proof to keep.

Evidence classification — retained, positive control.

[test/worker.test.js L91](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L91) [test/worker.test.js L84](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L84) [src/index.html L702](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.html#L702) [README.md L137](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/README.md#L137)

## Executed checks

**Baseline** — Exit 0. All 15 tests in four suites passed, with zero skipped.

```text
From evidence/public/lempicka run python3 run-controls.py stock-suite (npm run test:worker in an isolated source copy).
```

**Fault** — Exit 0. All 15 stock tests still passed when every multipart data URI declared image/png.

```text
python3 run-controls.py png-only-suite
```

**Control** — The added multipart JPEG case passed on stock (exit 0) and failed only for the image/png versus image/jpeg mismatch on the fault (exit 1). Both outbound requests carried all 59,155 fixture bytes.

```text
python3 run-controls.py jpeg-clean and python3 run-controls.py jpeg-png-only
```

**Allowed** — Exit 0. Renaming the same uploaded photo to Portrait (edited).JPEG retained its declared image/jpeg type and original bytes.

```text
python3 run-controls.py jpeg-allowed-name
```

**Control** — Exit 1 in the original PNG deep equality assertion after clearing the high bit in multipart conversion.

```text
python3 run-controls.py png-byte-loss
```

**Baseline** — npm test exited 0 with HTTP 200 and https://images.invalid/portrait.jpg from the stock local Worker. The outbound fixture observed one prediction.

```text
python3 run-controls.py smoke-clean
```

**Fault** — npm test exited 0, printed success and undefined for the URL. The scratch Worker returned image in place of output, with HTTP 200.

```text
python3 run-controls.py smoke-renamed-output
```

**Control** — The original selected Worker's parsed response assertion exited 1 on the same rename. The output URL itself was preserved.

```text
python3 run-controls.py worker-renamed-output
```

**Allowed** — npm test exited 0 and printed the different path and query https://images.invalid/archive/final.jpeg?rev=2.

```text
python3 run-controls.py smoke-allowed-url
```

**Control** — An upstream fixture returned 503. The Worker returned 502 and npm test reported the provider error and exited 1.

```text
python3 run-controls.py smoke-upstream-error
```

## Invariant owner and independent checks

The multipart branch already owns construction of the outbound data URI from a single File (src/index.js:53 and src/index.js:69). Testing two declared types and the actual payload covers that one owner without introducing a second MIME lookup or application type. The Worker produces the success response at src/index.js:151, while the smoke parses data from an independently selected HTTP endpoint at test/test.js:35. Its success decision can require a usable URL before printing it. Retain both the independent byte oracle and the local Worker's response-shape check.

## Proposed pull requests

### Create · Check JPEG media type and payload in the multipart Worker test

Extend test/worker.test.js at the existing multipart owner. Both PNG and JPEG should reach the outbound request with the declared type and original bytes. A hard-coded PNG must fail the JPEG row, and filename changes may pass.

The frozen open PR list is empty. Merged PR #2 introduced the existing PNG fixture.

### Create · Fail the Worker smoke command when its output URL is missing

At test/test.js:35 make the command's exit reflect the output required by its consumer. A valid URL with a path and query should pass. An absent URL or HTTP error should fail. The existing Worker response test supplies independent protection.

No open PR in the frozen records. Merged PR #1 handles error status, merged PR #2 retains the smoke, and November 26 lempicka-02 proposed this validation.

## Limits

- All Replicate responses were local fixtures and used disposable local KV. No deployed Worker, live provider, browser rendering, prompt aesthetics or production persistence was exercised.
- The multipart controls establish the outgoing declared media type and bytes at the provider request boundary. Provider image decoding was outside the experiment.
- The missing output URL and fixed media type were isolated changes to scratch Workers. Both unmodified paths produced the expected results.

## Tooling observation

A second declared media type plus a separate byte comparison distinguished MIME preservation from binary fidelity. Sending the same public response-field rename through both npm commands identified which existing assertion already catches it.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/README.md) | `9293767d4be827f10e09bf12b94324e8c93d07b6` |
| [package.json](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/package.json) | `e4b8ebea5aaae919eae4247b7838311a42fb1565` |
| [package-lock.json](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/package-lock.json) | `5cfb7b76ae7e46e7ee20a1e876c7595a175e9cef` |
| [specs/lempicka_spec.md](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/specs/lempicka_spec.md) | `21ee5658627c531b29e8958b289264fcc907f319` |
| [src/index.html](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.html) | `81c2cbab653b319a0fa72d1cfa47001d2ff3bc17` |
| [src/index.js](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js) | `876f1cc16ef037b34ab2dec9aa46453e0eb70391` |
| [src/prompt.js](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/prompt.js) | `293cb25ed3ecfc173d1df605be05516c509214f0` |
| [test/compare-prompts-v2.js](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/compare-prompts-v2.js) | `8a5cb727512273a70cd14fca4afbcafb663f0ed1` |
| [test/test-small.jpg](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/test-small.jpg) | `20981a1ce662301a06a81332c40ee2b97331f79a` |
| [test/test.js](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/test.js) | `7b21c65c615276b9fab3a8100621be47da1b74b5` |
| [test/worker.test.js](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js) | `b5a558f7b17c673c9700da7050deddd4b760f76c` |
| [wrangler.jsonc](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/wrangler.jsonc) | `25b59de37af394296f1002e5b61832d7a032b93b` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [controls.log](../evidence/lempicka/controls.log) | `7fcedaabb57481aca42b21fa10f4562505caff91014f11e4b82ac929f43993d2` |
| [multipart-case.js](../evidence/lempicka/multipart-case.js) | `ba16ec3c3d7d7c05e8faf3a6510f404ac775007a311a5972b57c5d0acf9950fd` |
| [run-controls.py](../evidence/lempicka/run-controls.py) | `e8fee44b30d5f9ae94151bdfb317fe8ab9d6a4ee2fd3a1d127c9792659002eb7` |
| [smoke-worker.mjs](../evidence/lempicka/smoke-worker.mjs) | `a69e2e5d70cac46f093e764a8b85ec9cbf1e065f0ccb638bf1a7881402009329` |

The GitHub snapshot returned no check-run records for the frozen commit.

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Make prompt scripts fail loudly and use the shipped prompt](https://github.com/adewale/lempicka/pull/1) | `test/test.js`, `test/worker.test.js` |
| [#2 Test audit: add hermetic workerd tests for the Worker](https://github.com/adewale/lempicka/pull/2) | `src/index.js`, `test/test.js`, `test/worker.test.js` |
