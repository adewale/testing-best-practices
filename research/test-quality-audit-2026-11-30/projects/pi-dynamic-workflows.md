# adewale/pi-dynamic-workflows

The exported parser returned a number for phase detail and a boolean for phase model. Both published TypeScript interfaces promise optional strings. A scratch validation change rejected both inputs and preserved valid metadata. The existing display suite independently caught a regression that hid the current empty phase. The fork's only recorded PR maintains GitHub Actions, so the proposed parser change is deferred to the package owner.

Frozen default branch `main` at [`2d0fffc54cfa`](https://github.com/adewale/pi-dynamic-workflows/tree/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385).

## Reviewed scope

The frozen tree has 22 blobs, four TypeScript test files and three GitHub Actions workflows. The sample follows authored phase metadata through the exported parser and follows recorded phase state through the progress renderer. README.md:169 describes the project as a prototype. The package names Michaelliv/pi-dynamic-workflows and its author at package.json:44. The only fork PR, merged #1, changed action pins, their checker and Dependabot. The available PR history establishes a fork maintenance role for CI and supplies no parser-maintenance change.

**Main-branch CI** — .github/workflows/ci.yml:16 selects Node 22 and npm test on main pushes and pull requests to main. package.json:25 selects Biome, a TypeScript build and tsx unit tests.

Exact-SHA push run 42037677641, job 127279963132, succeeded on November 5. The cached log for that same job records 24 passed and zero skipped across seven display, eleven parser, five runtime and one tool test. This is also the latest captured main CI run.

**Local parser and progress display** — Node's test runner with the locked tsx loader selected three ordinary parser rows and the entire seven-test display file. A separate metadata-only fixture called parseWorkflowScript through src/index.ts:28. Each input was a literal header with no workflow body.

Node 24.22.3 with tsx 4.22.3 and Acorn 8.16.0 from a private copy of preinstalled dependencies. Three parser and seven display tests passed on the pin. The separate return-type checks failed twice, then passed after the scratch validation change.

**Action pinning and tagged release** — .github/workflows/action-pinning.yml:29 runs the pinning check. .github/workflows/release.yml:5 selects v* tags and .github/workflows/release.yml:33 defines the publishing job after its test prerequisite.

Exact-SHA push run 42037677640, job 127279963605, succeeded on November 5 and is the latest captured main pinning run. The frozen receipt has no tag or publication run at this revision. Neither workflow was invoked locally.

## Findings and retained proof

### The parser returns non-string values for optional phase text

After successful parsing, a phase detail or model value is either absent or a string. A phase with just a title and a phase with distinct detail and model strings are both valid.

src/workflow.ts:258 validates the constructed metadata before returning it, but the per-phase loop at src/workflow.ts:380 checks only the title. On the pinned source, two calls through src/index.ts:28 returned detail as number 17 and model as boolean false. The title-only and string-valued controls passed. Each malformed row failed the independent output check, exit 1. A scratch guard rejected each at its own field and all three checks passed, exit 0. The native parser sample passed on both versions. tests/workflow-runtime.test.ts:88 checks the separate runtime phase(title) argument.

Expected behavior comes from The library declares detail?: string and model?: string at src/workflow.ts:7 and exports the parser and metadata types at src/index.ts:21. The separately shipped authoring declarations at types/workflow.d.ts:21 make the same promises. tests/workflow-parser.test.ts:20 expects both valid strings to survive.

Validate optional detail and model at the parser's existing phase-validation step. Preserve the native positive round-trip and add independent single-field cases to the parser suite. Defer a fork change pending ownership of this inherited parser.

History comparison — related mechanism. November 26 pi-dynamic-workflows-02 also found runtime values outside a public declaration. Its failed agent branches returned null and required wider authoring types. Here the declared metadata is input to a parser that should establish its return type. November 26 findings 01 and 03 concerned the tarball and pending work. The November 29 completion and budget findings, and the November 23 all-PR audit's merged #1, concerned separate owners.

Evidence classification — witnessed, product behavior, construction.

[tests/workflow-runtime.test.ts L88](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-runtime.test.ts#L88) [tests/workflow-parser.test.ts L20](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-parser.test.ts#L20) [types/workflow.d.ts L21](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/types/workflow.d.ts#L21) [src/workflow.ts L7](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/workflow.ts#L7) [src/workflow.ts L258](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/workflow.ts#L258) [src/workflow.ts L380](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/workflow.ts#L380) [src/index.ts L28](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/index.ts#L28) [src/index.ts L21](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/index.ts#L21)

### Display tests distinguish the active empty phase from an unused outline row

The live display retains the active phase while it has zero agents and hides other empty phases.

All seven display tests passed with src/display.ts:152 intact. Removing the active-phase exception in a scratch copy made exactly the named active-empty test fail, exit 1 with six remaining passes. Reversing the order of the two pure comparisons allowed all seven tests to pass again, exit 0.

Expected behavior comes from README.md:50 makes the declared outline optional and README.md:76 describes omission of an untaken phase. tests/workflow-display.test.ts:55 requires a populated Scan row while hiding the unused Review row. tests/workflow-display.test.ts:67 independently requires the active Scan 0/0 row.

Retain both assertions. They distinguish the two observable rows using plain snapshots. The optional metadata validation can change independently.

History comparison — no finding. The November 26 Retain and scope section identified the newest-log display assertion. November 29 examined progress after completion. This observation tests visibility of the current zero-agent phase.

Evidence classification — retained, positive control.

[tests/workflow-display.test.ts L55](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-display.test.ts#L55) [tests/workflow-display.test.ts L67](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-display.test.ts#L67) [src/display.ts L152](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/display.ts#L152) [README.md L50](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/README.md#L50) [README.md L76](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/README.md#L76)

## Executed checks

**Baseline** — Parser 3/3 and display 7/7 passed on the frozen source, each exit 0.

```text
From the audit root, python3 evidence/public/pi-dynamic-workflows/replay.py. In its private source copy the baseline uses node --import tsx --test --test-reporter=spec --test-name-pattern='accepts literal workflow metadata|accepts static template literals|requires name and description' tests/workflow-parser.test.ts, and separately the same runner on tests/workflow-display.test.ts.
```

**Control** — One positive case passed, covering both omitted and present strings. Two cases failed with the returned number 17 and boolean false, exit 1.

```text
replay.py, Pinned metadata contract, runs node --import tsx --test --test-reporter=spec phase-fields.test.ts against the frozen source.
```

**Control** — The errors identified detail and model separately. The same fixture passed 3/3 and the same native sample passed 3/3, each exit 0.

```text
replay.py, With scratch optional-field validation, repeats the same phase-fields.test.ts command after checking the two fields in the existing validation loop. Native parser sample with scratch validation repeats the three named original parser tests.
```

**Fault** — Six passed, one failed, exit 1. The active-empty test could no longer find the specified Scan 0/0 row.

```text
replay.py, Fault: hide the current empty phase, changes only the empty-phase guard in the scratch copy and runs node --import tsx --test --test-reporter=spec tests/workflow-display.test.ts.
```

**Allowed** — All seven passed, exit 0. Replacing each scratch file with its original bytes also matched the frozen source, and the replay exited 0.

```text
replay.py, Allowed: reorder the pure guard conditions, reverses the comparisons in the original guard and repeats the full display-file command.
```

## Invariant owner and independent checks

evaluateLiteral creates each metadata object at src/workflow.ts:270. validateMeta claims the WorkflowMeta type at src/workflow.ts:370 and parseWorkflowScript publishes it at src/workflow.ts:261. Establish both optional-field types there before returning the newly constructed value. The guarantee is about what the parser hands out. Its objects remain mutable by callers. Keep the accepted round-trip and required-field tests at tests/workflow-parser.test.ts:16 and tests/workflow-parser.test.ts:38. The renderer at src/display.ts:152 has an independent phase-visibility contract.

## Proposed pull requests

### Defer · Validate optional phase detail and model before returning workflow metadata

At the parser's next maintained change, check both fields in validateMeta and prove that a numeric detail and a boolean model cannot escape as strings. Retain title-only and distinct string-valued cases. The metadata belongs to the package named at package.json:44. The fork history establishes maintenance of GitHub Actions, so a separate fork patch is deferred.

No open PRs in the frozen fork inventory. The sole prior PR, merged #1, changed .github/workflows/ci.yml, .github/workflows/release.yml, .github/workflows/action-pinning.yml and .github/dependabot.yml. It left parser code, public declarations and parser tests outside its scope. Upstream PR status was outside the fork inventory.

## Limits

- The local sample used Node 24.22.3. Hosted Node 22 results for the pinned commit supply full-suite evidence. The local replay used only the parser and renderer, without running workflows, agents, providers, package publication or the remaining tests.
- The typed library source export was exercised directly. Package assembly and registry consumption were outside this sample. The November 26 tarball result remains a separate historical finding.

## Tooling observation

A positive round-trip included both optional fields and still let the parser return out-of-contract values. Pairing the public return declaration with one ordinary, wrong-typed value per field gave a focused construction check without executing the workflow.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/dependabot.yml](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/.github/dependabot.yml) | `2116e8c63076282a18ae2169be0f3165fcad7d13` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [.github/workflows/ci.yml](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/.github/workflows/ci.yml) | `3e45a14c67bdff11e792d0e63801e261ddd53a00` |
| [.github/workflows/release.yml](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/.github/workflows/release.yml) | `476cf80280f00af38a0eebba220114c95aa2e75d` |
| [README.md](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/README.md) | `3279e86344aa77e955aec022ccc8635ee07443ba` |
| [extensions/workflow.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/extensions/workflow.ts) | `4a2975915e638e73d9eeb76f025c76335b4f969c` |
| [package-lock.json](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/package-lock.json) | `2d4fefb46053e4405601c2cf458e546abd4cfe52` |
| [package.json](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/package.json) | `1a68b3a6140ebe706565e649046ba1f8062c67e0` |
| [src/agent.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/agent.ts) | `384fd2c822ccc6566702afb3d86f40a24018cb61` |
| [src/display.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/display.ts) | `03357588a677fc97c0d126ac1cd4665c48703b05` |
| [src/index.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/index.ts) | `235254666c961b279821acf5d9078f6658596f35` |
| [src/structured-output.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/structured-output.ts) | `ab5a242887c7ac7b8cc7c1c0c040f5954ab346ce` |
| [src/workflow-tool.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/workflow-tool.ts) | `f5c3162be85243d4f16312c21e322757fc7601cb` |
| [src/workflow.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/src/workflow.ts) | `b7f03acbc96afd360adb0f0802c57f792dfb8fd6` |
| [tests/workflow-display.test.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-display.test.ts) | `db0eab9b63fcdf93a8adabaacb0a35d971491083` |
| [tests/workflow-parser.test.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-parser.test.ts) | `e060e7b0f3062f0344af8501ad1d74ae972b64d2` |
| [tests/workflow-runtime.test.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-runtime.test.ts) | `3b77df179aed42efe7764db0e03dffadad9e1750` |
| [tests/workflow-tool.test.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tests/workflow-tool.test.ts) | `ab1c39c1947a9cb9942e2bf364cc5fba8f8767f6` |
| [tsconfig.json](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/tsconfig.json) | `9b4a65e90926506484db6cf50a95dec618976aa1` |
| [types/workflow.d.ts](https://github.com/adewale/pi-dynamic-workflows/blob/2d0fffc54cfaf6a7915ca531ae4f0f7e27816385/types/workflow.d.ts) | `83345b4bc3a368a9a525d24ab16c29a12b175eae` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [observations.txt](../evidence/pi-dynamic-workflows/observations.txt) | `6ce0a4610a7db49849c6f6c7b21f8992e80a01c571c28f1ea636129816cb93ea` |
| [phase-fields.test.ts](../evidence/pi-dynamic-workflows/phase-fields.test.ts) | `56e0a773d8292f73c0147df9e3caf2dee553ef7189839c3f5d63f624d6e8b505` |
| [replay.py](../evidence/pi-dynamic-workflows/replay.py) | `3ef1a390468a0282d6eeee08977803bb50fee99e6dbe7cff2d9a6a44c2a0e9af` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Action pinning](https://github.com/adewale/pi-dynamic-workflows/actions/runs/42037677640) | push | success |
| [CI](https://github.com/adewale/pi-dynamic-workflows/actions/runs/42037677641) | push | success |
