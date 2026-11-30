# adewale/next-starter-template

The two commits after the Cloudflare starter import personalized the welcome page. The repository supplies build, lint and preview commands and has no behavior test suite to repair. Its npm check command propagated failures from both the build and typecheck in an offline routing control. No test-quality PR is warranted.

Frozen default branch `main` at [`585e55d5c29f`](https://github.com/adewale/next-starter-template/tree/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1).

## Reviewed scope

Inventoried all 21 blobs, including the absence of test files and GitHub Actions workflows. Read the home route, layout, styles, package scripts and framework configuration, including the generated type header. The retained import-to-head comparison covers two commits and three changed lines in src/app/page.tsx. The sample covers npm command dispatch. Browser output and real framework execution remain unverified.

**Repository behavior tests** — No package test entry point or test files in the frozen tree. npm run listed the available commands.

The frozen GitHub responses had zero check runs and zero workflow runs for the exact SHA, and zero recent main workflow runs. No hosted verdict was available.

**Build, typecheck and lint** — npm run check invokes npm run build && tsc. npm run lint selects Next lint with the Next and TypeScript presets (package.json:36, eslint.config.mjs:12).

Real npm 11.19.1 dispatched the pinned check script to controlled child executables. Local routing and exit statuses were observed. Build, typecheck diagnostics and lint were not run against the application.

**OpenNext package and preview** — README.md:52 describes a local preview. package.json:40 builds through the Cloudflare adapter before starting preview. wrangler.jsonc:7 names the generated Worker and wrangler.jsonc:12 the assets directory.

Configuration inspected. No real OpenNext packaging, preview, or deployment result was available.

## Findings and retained proof

### Keep the build and typecheck command for this customized starter

The check script runs TypeScript after a successful Next build, exits on a failed build, and returns a later typecheck failure to npm. Editing the welcome message is a documented use of the starter.

src/app/page.tsx:17 invites editing and src/app/page.tsx:24 and src/app/page.tsx:26 contain the personalized copy. src/app/layout.tsx:30 renders children directly. On package.json:36, two successful children yielded npm exit 0. Build exit 7 ended the command before tsc. Typecheck exit 2 propagated after a successful build. A successful build emitting a warning still dispatched tsc and exited 0.

Expected behavior comes from package.json:34 and package.json:36 declare the commands and their shell ordering. README.md:13 identifies the upstream starter and README.md:43 invites edits to the page. The two post-import edits are accounted for by history.json and import-to-head.json in the retained evidence.

Retain the existing npm command. The welcome-page edits supply no independent business rule or specified greeting that would justify a regression suite or CI proposal. The adapter preview keeps its separate packaging role.

History comparison — no finding. The November 23 catalogue contained zero PRs, and the frozen open-PR list is empty. The November 26 retained_verification section identified this build/typecheck command. Its product_observations section separately recorded the README.md:54 log-tail command issue. The November 29 Local check covered build failure in the preview and deploy scripts. This review exercised the check script and its later typecheck failure.

Evidence classification — witnessed, positive control.

[src/app/layout.tsx L30](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/src/app/layout.tsx#L30) [src/app/page.tsx L17](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/src/app/page.tsx#L17) [src/app/page.tsx L24](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/src/app/page.tsx#L24) [src/app/page.tsx L26](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/src/app/page.tsx#L26) [package.json L36](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/package.json#L36) [package.json L34](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/package.json#L34) [README.md L13](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/README.md#L13) [README.md L43](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/README.md#L43)

## Executed checks

**Control** — Exit 0. npm listed start, build, cf-typegen, check, deploy, dev, lint and preview. It listed no test command.

```text
npm --offline --prefix /workspace/test-quality-audit-2026-11-30/sources/next-starter-template run
```

**Baseline** — From the audit root, the harness copied the exact manifest and invoked npm --offline --silent run check in a temporary project. Both recording executables succeeded. npm called next build then tsc and exited 0. The four-case harness exited 0.

```text
python3 evidence/public/next-starter-template/check-routing.py sources/next-starter-template
```

**Fault** — When next build exited 7, npm exited 7 and the tsc recorder received no call. When tsc exited 2 after a successful build, both calls were recorded and npm exited 2.

```text
python3 evidence/public/next-starter-template/check-routing.py sources/next-starter-template
```

**Allowed** — The successful build emitted 'warning from successful build' on stderr. npm continued to tsc and exited 0.

```text
python3 evidence/public/next-starter-template/check-routing.py sources/next-starter-template
```

## Invariant owner and independent checks

Home returns fixed content, and the visitor's color scheme selects CSS variables (src/app/page.tsx:3, src/app/globals.css:15). There is no application-owned visitor state to constrain. The shell already decides whether to start typechecking from the build exit status at package.json:36. The independent OpenNext packaging boundary and static asset cache policy at public/_headers:2 remain appropriate to their respective tools.

## Limits

- The checkout had no installed Next dependencies. The subprocess controls used real npm with recording child commands and establish only ordering and failure propagation.
- The actual build, lint, compiler, rendered page, OpenNext output and Cloudflare runtime were outside execution coverage. The upstream demo URL in README.md:19 identifies a separate deployment.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/README.md) | `2b98066b559edf1d245e5e4b6e2074411c237e86` |
| [package.json](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/package.json) | `bbeb7acd41c0c83ed3a254db00ef14358c0f58c1` |
| [src/app/page.tsx](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/src/app/page.tsx) | `f546ed5337e718ee8de2b1a2dcec740a27b76476` |
| [src/app/layout.tsx](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/src/app/layout.tsx) | `f7fa87eb875260ed98651bc419c8139b5119e554` |
| [src/app/globals.css](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/src/app/globals.css) | `a2dc41ecee5ec435200fe7cba2bde4107f823774` |
| [next.config.ts](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/next.config.ts) | `2f1ebc1b7e310ec3325097f37011ca684cc79864` |
| [open-next.config.ts](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/open-next.config.ts) | `590880c985b80187aec8606b9464392e0ef81ce4` |
| [eslint.config.mjs](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/eslint.config.mjs) | `c85fb67c463f20d1ee449b0ffee725a61dfb9259` |
| [postcss.config.mjs](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/postcss.config.mjs) | `c7bcb4b1ee14cd5e25078c2c934529afdd2a7df9` |
| [tsconfig.json](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/tsconfig.json) | `b1555a5ac9ce9f3ab7c8772dbc2968daa673ed7a` |
| [env.d.ts](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/env.d.ts) | `9308156aeb06f23658049428abf9fcb7655c9d54` |
| [wrangler.jsonc](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/wrangler.jsonc) | `d7a17cee46e8583652d5c6ccfa436d087c7d5745` |
| [public/_headers](https://github.com/adewale/next-starter-template/blob/585e55d5c29f9bb977b5883c95ebe9eb5a965cc1/public/_headers) | `fcf9539e811fd042af27af30d28a680281a381e7` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [check-routing.py](../evidence/next-starter-template/check-routing.py) | `d3dfa5d9bd3a002167ae83dcd7ba058d9371c8a90a8a49b2e975680d0bfad9d1` |
| [check-routing.txt](../evidence/next-starter-template/check-routing.txt) | `763b64a042247bcc04440f441461d8db259f3ab34bcd99f4e43136ead7226e86` |
| [history.json](../evidence/next-starter-template/history.json) | `978b7b6c96590c07c5feb537d9eee85b518dc8e9a78b38ad891cea701edf162d` |
| [import-to-head.json](../evidence/next-starter-template/import-to-head.json) | `24b8d323091f0226eb8d750cfbba67c317bc4191b2c5390575dfdbd12bfab15c` |

The GitHub snapshot returned no check-run records for the frozen commit.
