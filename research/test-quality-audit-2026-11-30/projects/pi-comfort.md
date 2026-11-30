# adewale/pi-comfort

The latest-response command correctly writes and opens a quoted, extensionless filename with .html appended. Removing suffix handling from that command in scratch left nine selected repository tests green. A command-to-file check caught the wrong filename. The existing argument test caught a separate regression that truncated quoted paths.

Frozen default branch `main` at [`93849e887dd2`](https://github.com/adewale/pi-comfort/tree/93849e887dd299467a7e40da1aeade0e31581147).

## Reviewed scope

The complete tree has 11 blobs, one runtime extension and three test files. All three test files were read. The sample follows the README’s output-path promise through the registered latest-response command, with the session command as a sibling control. Nine of 13 checked-in cases ran, including the real Chromium session-page interaction. The packaged editorial skill and reference material are outside this executable contract.

**Checked-in Node and browser tests** — package.json:26 runs node --test test/*.test.mjs. The local name filter selected all four export tests, four Markdown cases and one session-page browser case.

Nine passed locally on Node 24.22.3, Playwright 1.56.1 and system Chromium 156.0.8078.79. The frozen query returned zero exact-SHA check runs, exact-SHA workflow runs and recent main workflow runs. The tree contains no Actions workflow.

**Registered command to local file** — Audit probe node --test path-probe.mjs invokes the two registered handlers. Each receives one quoted path without a suffix and one with .htm.

Four passed on the frozen source. The probe reads the real temporary file at the moment the recorded opener receives its path. It supplies synthetic Pi branch entries and a successful opener return.

**Pi extension load smoke** — npm run check:extension at package.json:27 invokes Pi with --help.

The live Pi CLI was outside this offline sample. This script has no captured exact-revision receipt.

## Findings and retained proof

### The output-path tests miss a dropped .html suffix at the registered command

When /export-to-browser receives a quoted output path with no extension, the exported page is written and handed to the opener at that path with .html appended.

test/export-to-browser.test.mjs:6 checks the parsed path. The registered latest-response handler chooses the final path at extensions/export-to-browser.ts:431 and passes it to the writer and opener at extensions/export-to-browser.ts:433. Bypassing ensureHtmlPath only at line 431 left all nine selected tests green. The probe found the reply in review.v1/notes draft at handoff and expected review.v1/notes draft.html. The explicit .htm case and both sibling-command cases passed.

Expected behavior comes from README.md:14 through README.md:17 promises quoted paths and automatic .html. The expected filename comes directly from the supplied name and documented suffix. The retained .htm spelling in the comparison case follows the existing-extension branch at extensions/export-to-browser.ts:36.

Add a registered-command regression with a temporary directory and a recording opener. Check the final published name and that the file already contains the chosen reply. Preserve the existing-extension example.

History comparison — unmatched in reviewed history. Merged PR #1 covered portable loading and browser interaction. PR #2 covered Markdown rendering and Copy serialization. The November 26 findings pi-comfort-01 through pi-comfort-04 concern whitespace loss, answer selection or pairing, and a private identifier. The November 29 fence and image-only prompt sections concern renderer state and turn ownership. None records the filename assertion.

Evidence classification — witnessed, missed fault.

[extensions/export-to-browser.ts L36](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/extensions/export-to-browser.ts#L36) [extensions/export-to-browser.ts L431](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/extensions/export-to-browser.ts#L431) [extensions/export-to-browser.ts L433](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/extensions/export-to-browser.ts#L433) [test/export-to-browser.test.mjs L6](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/test/export-to-browser.test.mjs#L6) [README.md L14](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/README.md#L14) [README.md L17](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/README.md#L17)

### The quoted-path parser assertion catches truncation at a space

Quoting preserves the space in a filename. A plain unquoted argument can end at the first whitespace.

Tokenizing the captured quoted value at its first whitespace in extensions/export-to-browser.ts:23 caused the native case to fail at test/export-to-browser.test.mjs:10. It returned ~/Desktop/out and expected ~/Desktop/out file.html. The other eight selected native cases passed.

Expected behavior comes from README.md:16 advertises quoted paths. The paired literals in test/export-to-browser.test.mjs:9 and test/export-to-browser.test.mjs:10 define the distinct expected parser results.

Keep the parser examples. They identify the parsing error directly. The command-level case covers the later filename and file handoff.

History comparison — no finding. PR #1 preserved these parser examples while replacing the host-specific test loader. The November 26 pi-comfort-02 recommendation also retained the quoted-argument cases.

Evidence classification — retained, positive control.

[extensions/export-to-browser.ts L23](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/extensions/export-to-browser.ts#L23) [test/export-to-browser.test.mjs L9](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/test/export-to-browser.test.mjs#L9) [test/export-to-browser.test.mjs L10](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/test/export-to-browser.test.mjs#L10) [README.md L16](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/README.md#L16)

## Executed checks

**Baseline** — Exit 0. Nine selected native cases and four independent command cases passed. The extension started from Git blob fbfc7310a654dbed35d7e7c49e42234fe1ac623f.

```text
python3 evidence/public/pi-comfort/verify-path.py baseline --browser-modules /tmp/pi-comfort-audit-3ik1lpyh/repo/node_modules
```

**Fault** — Exit 1. The native selection passed 9/9. The probe passed 3/4 and failed only for the extensionless latest-response filename. Its recorded file contained the expected reply.

```text
python3 evidence/public/pi-comfort/verify-path.py fault --browser-modules /tmp/pi-comfort-audit-3ik1lpyh/repo/node_modules
```

**Allowed** — Exit 0. Rewriting the suffix helper with an early return for an existing extension and string concatenation otherwise preserved all nine native and four command cases.

```text
python3 evidence/public/pi-comfort/verify-path.py allowed --browser-modules /tmp/pi-comfort-audit-3ik1lpyh/repo/node_modules
```

**Control** — Exit 1. Splitting the quoted basename at whitespace failed the checked-in parsing assertion, leaving eight native cases green. All four command cases detected a truncated filename.

```text
python3 evidence/public/pi-comfort/verify-path.py quote-control --browser-modules /tmp/pi-comfort-audit-3ik1lpyh/repo/node_modules
```

## Invariant owner and independent checks

ensureHtmlPath at extensions/export-to-browser.ts:36 owns the suffix rule. The two registered handlers separately choose whether to apply it at extensions/export-to-browser.ts:410 and extensions/export-to-browser.ts:431. Each passes one local outputPath to both the writer and the opener. A shared output-path resolver could centralize that decision if the commands change. The on-disk file and the path handed to the opener remain independent observations.

## Proposed pull requests

### Create · Test the filename written and opened by /export-to-browser

Call the registered handler with a quoted relative path containing a space. Assert that the opener receives the expected .html filename and can read the reply there. Keep the explicit .htm spelling as a permitted input. This catches the demonstrated wiring regression with the existing Node runner and a temporary directory.

The frozen open-PR inventory was empty. Merged PRs #1 and #2 concern other parts of the export pipeline.

## Limits

- Four of 13 checked-in cases were outside the selection, covering the response-page clipboard and Markdown encoding or link behavior. The evidence applies to the nine named cases.
- The browser case ran on system Chromium 156 in place of Playwright’s bundled Chromium. The command probe used synthetic Pi input and recorded the OS opener. Live Pi, native desktop launch and other operating systems were outside the sample.

## Tooling observation

A parsed filename and a published filename can differ even when the same example appears in both checks. Observing the existing file at the opener boundary distinguished the command wiring fault from the quoted-token fault.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/README.md) | `90e365ddefe2bb8720cb3fa0d126af4d61567031` |
| [package.json](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/package.json) | `7fc71056b5c93daf54c4d86372cf4d6f1f734de2` |
| [extensions/export-to-browser.ts](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/extensions/export-to-browser.ts) | `fbfc7310a654dbed35d7e7c49e42234fe1ac623f` |
| [test/export-to-browser.test.mjs](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/test/export-to-browser.test.mjs) | `e23ead1f2e957949b365cc7ffa9599994f0e65cd` |
| [test/markdown.test.mjs](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/test/markdown.test.mjs) | `4fbd8fa9edf4ca808185fee14c86190e295cd7a3` |
| [test/browser.test.mjs](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/test/browser.test.mjs) | `170988b2316853ceb8e6f045c932f3bced19d469` |
| [docs/comfort-options.md](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/docs/comfort-options.md) | `86c291b8ea7c502f5ecfe077d9c44bc8fbd09d90` |
| [skills/opus-attractor/SKILL.md](https://github.com/adewale/pi-comfort/blob/93849e887dd299467a7e40da1aeade0e31581147/skills/opus-attractor/SKILL.md) | `1ee470652a566633e8f180a68d0faf85807e02f0` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [allowed.txt](../evidence/pi-comfort/allowed.txt) | `ab0f68e5446cf769adea9b2da5daad8f5c3186d76663d23ada2d1bf23502797c` |
| [baseline.txt](../evidence/pi-comfort/baseline.txt) | `a4e1106d2df521b956c3d35370324ec8ad09d07587b3bc1b3838dd7ae26abf98` |
| [fault.txt](../evidence/pi-comfort/fault.txt) | `72515542f37deef5b199848fca9a3a8c1cb0e36285a1077ce6db1003a8953ad9` |
| [path-probe.mjs](../evidence/pi-comfort/path-probe.mjs) | `8a02109c72e04b1233968912c1a7847910155e2443bccd9d3314e456773410fc` |
| [quote-control.txt](../evidence/pi-comfort/quote-control.txt) | `42e1da282dffb7232bfb1de704ae9d237e85612d17a6aac22e7aa0186a0d4f65` |
| [verify-path.py](../evidence/pi-comfort/verify-path.py) | `77e544b06244dd012accb9145d40e0ab0e7088a32460138c992c48c2dddbde4e` |

The GitHub snapshot returned no check-run records for the frozen commit.

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Make the tests portable and test the generated pages in real Chromium](https://github.com/adewale/pi-comfort/pull/1) | `test/export-to-browser.test.mjs` |
| [#2 Test audit: test renderer escaping and Copy payload; fix wrapped list lines](https://github.com/adewale/pi-comfort/pull/2) | `extensions/export-to-browser.ts`, `test/export-to-browser.test.mjs` |
