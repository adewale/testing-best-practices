# adewale/who-to-bother-at-on-x

The fork's only unique commit maintains GitHub Actions. Its pin check and the inherited company-data validator both passed on the frozen commit. In an offline replay, validation correctly rejected a missing description and accepted reformatted JSON. The sitemap generator silently dropped two valid synthetic company files and exited successfully. This reproduces an inherited publication defect previously reported on the same commit.

Frozen default branch `main` at [`ef8461712251`](https://github.com/adewale/who-to-bother-at-on-x/tree/ef84617122516fce7f09c26da9c5783bd55fe40e).

## Reviewed scope

The complete tree has 158 entries, including 133 blobs, two workflows and 36 eligible company JSON filenames. It has no conventional test or spec files and package.json:5 defines no test script. The sample covered both workflow selections, the validator, generated-schema ownership and the sitemap producer. Local application runs used synthetic records. The November 26 saved upstream comparison for this exact fork head places it one commit ahead of kulterryan/who-to-bother-at-on-x and 21 behind at that comparison. The unique commit changed only .github/workflows/action-pinning.yml, .github/workflows/validate.yml and .github/dependabot.yml. The November 30 frozen inventory records an unarchived fork, one merged PR and zero open PRs.

**Fork-maintained action pins** — Check action pins runs on pull requests, pushes, merge groups and manual dispatch. The job runs zizmor 1.32.0 offline against .github/workflows, selects unpinned-uses from its JSON and propagates the result at .github/workflows/action-pinning.yml:33 and .github/workflows/action-pinning.yml:46.

Exact main push 42038106618, job 127281441050, succeeded November 5. It is also the latest branch receipt in the frozen input. The unchanged enforcement step ran locally against both frozen workflows and returned 0 with zero selected findings.

**Company file validation** — The Validate workflow runs pnpm validate on pull requests and pushes to main and dev at .github/workflows/validate.yml:4 and .github/workflows/validate.yml:49. Its package entry at package.json:14 selects the runtime Valibot validator.

Exact main push 42038106624, job 127281440900, succeeded November 5. The saved job steps include successful dependency installation and Run validation. It is the latest branch receipt for this workflow. Local package-script controls observed both exit 0 and the expected field-specific exit 1.

**Generated sitemap membership** — package.json:6 and package.json:8 invoke the sitemap writer before development and builds. package.json:10 exposes generate-sitemap directly. The Validate job ends after the data validator.

The frozen input contains no exact-head CI result for sitemap generation or XML membership. The real generator wrote public/sitemap.xml in disposable directories. An independent XML read observed the missing paths and their recovery.

## Findings and retained proof

### Valid company filenames disappear from the generated sitemap

A conforming company JSON file contributes its matching company path to the sitemap. Only metadata files should be ignored.

The validator selects exact exclusions at src/scripts/validate-companies.ts:13 and src/scripts/validate-companies.ts:99. The sitemap instead excludes every basename containing template or schema at src/scripts/generate-sitemap.ts:29. On the unmodified sources, all three records passed validation. The generator exited 0 and emitted /fixture-control but omitted /schema-lab and /template-lab. The independent XML check exited 1. With only the sitemap filter changed in a scratch copy to exclude the exact metadata filename, the same records yielded all three paths and the XML check exited 0. The company-detail reader has a similar filter at src/app/$company.tsx:24. Its runtime behavior was outside this replay.

Expected behavior comes from CONTRIBUTING.md:106 promises automatic discovery of all company JSON files and identifies the filename stem as the route path. src/scripts/generate-sitemap.ts:23 describes enumerating all company IDs, and src/scripts/generate-sitemap.ts:61 renders a URL for each. The three expected paths came directly from synthetic filename/ID pairs. The membership assertion ignores XML element order, dates and unrelated paths.

Keep input validation. Have the publisher's owner align filename discovery and check the resulting membership through the emitted artifact. A successful schema check or generator process alone cannot certify which URLs were written.

History comparison — known replay. November 26 finding who-to-bother-at-on-x-01 and the November 29 section “a valid company filename is treated as schema metadata” identified the same substring filter on this SHA. This replay covers both slug words and an isolated repair through the sitemap. Earlier API and page-loader observations are historical. The November 23 catalogue identifies merged #1 as workflow maintenance.

Evidence classification — witnessed, product behavior, gate selection.

[src/scripts/validate-companies.ts L13](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/validate-companies.ts#L13) [src/scripts/validate-companies.ts L99](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/validate-companies.ts#L99) [src/scripts/generate-sitemap.ts L23](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/generate-sitemap.ts#L23) [src/scripts/generate-sitemap.ts L61](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/generate-sitemap.ts#L61) [src/scripts/generate-sitemap.ts L29](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/generate-sitemap.ts#L29) [src/app/$company.tsx L24](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/app/%24company.tsx#L24) [CONTRIBUTING.md L106](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/CONTRIBUTING.md#L106)

### The company validator reports the missing field and accepts JSON reformatting

Every company needs a description. Changing only object-key order and whitespace preserves validity.

src/scripts/validate-companies.ts:49 parses JSON and applies CompanySchema, then src/scripts/validate-companies.ts:83 turns a failed record into exit 1. With one description removed, the CLI accepted two peers, named widget-lab.json and description, reported one failure and exited 1. Restored inputs passed 3/3 with sorted keys and changed indentation. The frozen schema.json was present in every fixture and excluded from the three validated records.

Expected behavior comes from CONTRIBUTING.md:85 and CONTRIBUTING.md:93 specify a schema check and explicitly list description as required. src/data/companies/schema.ts:59 owns the runtime requirement, and src/data/companies/schema.json:91 publishes it for editors.

Retain the runtime boundary and its failing exit code for hand-authored files. The sitemap needs an independent membership assertion.

History comparison — no finding. The November 26 retained company-input-validation section exercised a different invalid field and an empty input directory. This replay added a missing description and an allowed formatting change.

Evidence classification — retained, positive control.

[src/scripts/validate-companies.ts L49](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/validate-companies.ts#L49) [src/scripts/validate-companies.ts L83](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/validate-companies.ts#L83) [src/data/companies/schema.json L91](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/data/companies/schema.json#L91) [src/data/companies/schema.ts L59](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/data/companies/schema.ts#L59) [CONTRIBUTING.md L85](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/CONTRIBUTING.md#L85) [CONTRIBUTING.md L93](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/CONTRIBUTING.md#L93)

## Executed checks

**Baseline** — The unmodified final shell step from the fork's pinning workflow ran against both frozen workflows with cached zizmor 1.32.0. It reported zero selected findings and exited 0.

```text
From /workspace/test-quality-audit-2026-11-30, run python3 evidence/public/who-to-bother-at-on-x/check.py fork-workflows
```

**Baseline** — npm --offline --silent run validate accepted 3/3. npm --offline --silent run generate-sitemap wrote all three expected synthetic company paths. Both package scripts and the XML check exited 0.

```text
python3 evidence/public/who-to-bother-at-on-x/check.py plain
```

**Fault** — The other two files passed. widget-lab.json reported “description: Invalid key: Expected "description" but received undefined”. The validator and probe exited 1.

```text
python3 evidence/public/who-to-bother-at-on-x/check.py missing-description
```

**Allowed** — Reordering keys and reindenting all three valid records preserved 3/3 validation and the three company paths. Both scripts and the XML check exited 0.

```text
python3 evidence/public/who-to-bother-at-on-x/check.py reformatted
```

**Allowed** — On the clean source, matching file/ID pairs schema-lab and template-lab passed validation alongside fixture-control. The generator found one company and exited 0. Both expected paths were absent from the written XML and the probe exited 1.

```text
python3 evidence/public/who-to-bother-at-on-x/check.py slug-words
```

**Control** — With exact metadata exclusion in the scratch copy of the sitemap writer, all three files passed again and their three paths appeared. Both package scripts and the same XML probe exited 0.

```text
python3 evidence/public/who-to-bother-at-on-x/check.py scratch-repair
```

## Invariant owner and independent checks

A contributor creates a JSON file at CONTRIBUTING.md:8. CompanySchema at src/data/companies/schema.ts:48 owns record shape, supplies the Company type through src/data/companies/schema.ts:75 and src/types/company.ts:2, and feeds editor-schema generation at src/scripts/generate-json-schema.ts:20. A valid record still has no authority over file discovery. Give catalog membership one filename-selection rule shared by the validator and publishing readers. Keep runtime parsing for manually contributed files, a result-level membership check for published artifacts, and the independent fork workflow pin policy.

## Proposed pull requests

### Defer · Preserve valid company filenames in catalog discovery

The application behavior is inherited. Defer a fork PR to the upstream application owner or a fork maintainer who takes on application changes. A repair should select the exact metadata filename and show the ordinary, schema-lab and template-lab fixture paths in the written sitemap while preserving field-error propagation. Other readers sharing the selection rule need their own integration proof.

The frozen November 30 fork snapshot lists zero open PRs. Its only historical PR, merged #1, changed the two workflow files and .github/dependabot.yml. It did not change the application or its validator command. The upstream repository's current PR state was outside scope.

## Limits

- The package scripts ran under Node 24.22.3 and npm 11.19.1 with copied lockfile versions of tsx 4.20.6 and Valibot 1.1.0. CI uses Node 22 and pnpm. The checks exercised synthetic inputs through the native scripts. No current directory record contents, browser routes, contribution services or full production build were exercised.
- The locally executed pinning step used the cached scanner. CI supplies the separate successful installation receipt. The fork's recorded divergence is from the saved November 26 comparison at this same head. Current upstream deployments and maintenance priorities were outside the review.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [AGENTS.md](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/AGENTS.md) | `c8b39065830480ddd69236ca7cbc769287c69ef0` |
| [README.md](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/README.md) | `3484c882e24c3b424ceb3419513f8ab68f0dbfb9` |
| [CONTRIBUTING.md](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/CONTRIBUTING.md) | `6764c4e60048055fbe67fcfe00041d4414e8445a` |
| [.github/dependabot.yml](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/.github/dependabot.yml) | `2116e8c63076282a18ae2169be0f3165fcad7d13` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [.github/workflows/validate.yml](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/.github/workflows/validate.yml) | `5253bb11413c9c3ecae8d3323025789dfc594b92` |
| [package.json](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/package.json) | `d4b2b780c523abf5f2d313600452226f526aeceb` |
| [pnpm-lock.yaml](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/pnpm-lock.yaml) | `dea7623bb026d8564ad4856034435034ac138a93` |
| [tsconfig.json](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/tsconfig.json) | `3c125f75f5c08ea2dc96a3f690dc56e77f8db29e` |
| [src/app/$company.tsx](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/app/%24company.tsx) | `e455e597442fcb5c7ddca8044d960857da845c8d` |
| [src/data/companies/schema.ts](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/data/companies/schema.ts) | `e4076d202f2fc5a6d0392ccc7dd51c04ba70a00f` |
| [src/data/companies/schema.json](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/data/companies/schema.json) | `d482ecefcbbf6fb0010db2622026ef3cc155956e` |
| [src/types/company.ts](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/types/company.ts) | `01b99c1cb8f22385fff516d6824e30c4afbaca27` |
| [src/scripts/generate-json-schema.ts](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/generate-json-schema.ts) | `ef0d4ee2d0e4ae1b7f9ca700dbf1cd8cfdf2677b` |
| [src/scripts/validate-companies.ts](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/validate-companies.ts) | `18d0f1ac9a60afb1bd413e298f37458f6b6de466` |
| [src/scripts/generate-sitemap.ts](https://github.com/adewale/who-to-bother-at-on-x/blob/ef84617122516fce7f09c26da9c5783bd55fe40e/src/scripts/generate-sitemap.ts) | `3dccddb8e79e36be7fda824021c5c0e5be3b33c3` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [check.py](../evidence/who-to-bother-at-on-x/check.py) | `9a382f5ac0faed539862dd011cb52bdbb86f3f8544cda1aec207a106f372e87d` |
| [controls.txt](../evidence/who-to-bother-at-on-x/controls.txt) | `987b5a99035a15b41d8e61804f7aefd42019f82648ddc9b337c328d502de37f6` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Action pinning](https://github.com/adewale/who-to-bother-at-on-x/actions/runs/42038106618) | push | success |
| [Validate](https://github.com/adewale/who-to-bother-at-on-x/actions/runs/42038106624) | push | success |
