# adewale/aha

A pending TypeScript stdio call receives a raw Node error when stdout emits an error. The client guide promises AhaMcpError with code transport_closed, which callers use to decide when to respawn. The complete client verification tier passed despite this discrepancy. Separately, the Go test for changed-package selection caught a verifier that unnecessarily scheduled an unchanged package.

Frozen default branch `main` at [`c05999c22d7e`](https://github.com/adewale/aha/tree/c05999c22d7e847b491384c30c1f581e78699735).

## Reviewed scope

The frozen tree has 418 blobs, including 161 Go test/benchmark files, two TypeScript runtime test files and three workflow files. Selected the client error contract at the stdio stream boundary and the Go verifier's changed-package selection, where a mistake can trigger an entire mutation run for an unchanged package. Read both TypeScript test entry points and the Go fixture and helper. Locally executed the client tier, one SDK reference leg and one named Go verifier test. Storage, adapter fixtures, archive compatibility, live R2, fuzzing and the wider Go suite are outside the local sample.

**TypeScript client verification** — Main pushes and PRs run scripts/verify.sh ci. Its ts step runs npm run typecheck and node --experimental-strip-types --test clients/typescript/test/stdio.test.ts (.github/workflows/ci.yml:40, scripts/verify.sh:145, scripts/verify.sh:292).

Main push run 42037175523, job 127278229470, succeeded on this exact SHA on November 5. Its log records 13 passed and zero skipped. The November 26 main runs in the recent list are Dependabot. Locally, bash scripts/verify.sh ts passed with cached TypeScript 5.9.3 and Node 24.22.3, all 13 tests ran. CI uses Node 22.

**MCP reference-server interoperability** — scripts/verify.sh:281 runs clients/typescript/test/stdio.conformance.test.ts against Python, TypeScript and Go servers. CI requires every leg at .github/workflows/ci.yml:42.

All three reference-server tests passed in the archived job 127278229470 log for the exact SHA. The locally selected Python FastMCP leg passed. Installed mcp was 1.29.0, whereas scripts/mcp-conformance/requirements.txt:6 pins 1.30.0.

**Go verifier contract** — scripts/verify.sh:89 runs go test ./... in CI. TestVerifyMutationDiffRunsInsideChangedPackagesOnly invokes scripts/verify.sh mutation with a real temporary Git repository and command-recording substitutes for Go and gremlins.

Exact-SHA job 127278229470 reports internal/testquality passed. Its summary is package-level. A local Go 1.27.4 named-file run of the unchanged repository test and its helper passed, using a copy of the qualified compiler cache, GOPROXY=off and GOTOOLCHAIN=local.

## Findings and retained proof

### Pending stdio calls lose the documented transport error code on a stdout error

After an ordinary stdout stream error, an outstanding typed call rejects with AhaMcpError and code transport_closed so the host can apply its recovery policy.

clients/typescript/transports/stdio.ts:181 drains pending requests with the error it receives. At :208 EOF creates AhaMcpError, while :209 hands the underlying Error directly to that same drain. After one successful call returned 17 sessions, a real Node PassThrough emitted a controlled read error. Both outstanding calls rejected as plain Error with code EIO. The same setup with EOF produced the documented class and code for both. The fixture in clients/typescript/test/stdio.test.ts:75 registers only data callbacks. Its wire-error test at :215 checks class, -32000 and message for a valid JSON-RPC error frame. The independent SDK route at clients/typescript/test/stdio.conformance.test.ts:37 exercises a tool-reported error.

Expected behavior comes from clients/typescript/README.md:93 documents the class, :105 shows the host's respawn branch and :116 explicitly assigns transport_closed to process exit or stdio stream error. The typed public status call delegates to this transport at clients/typescript/aha-mcp.ts:368.

Normalise the stdout error at the transport boundary and add a real-stream regression for callers already awaiting responses. Keep the numeric wire-error assertion, the tool-error conformance case and the EOF control. A one-line disposable correction made both pending callers receive the documented error.

History comparison — related mechanism — November 26 aha-04 covered an isError tool reply and a conformance assertion that accepted any exception. The November 29 section “A stdio call after child exit remains pending” witnessed a fresh call made after EOF. This reproduction concerns a different terminal event and callers already waiting when it occurs. Here both promises settle, with the wrong public error type and code.

Evidence classification — witnessed, product behavior.

[clients/typescript/test/stdio.conformance.test.ts L37](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/test/stdio.conformance.test.ts#L37) [clients/typescript/transports/stdio.ts L181](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/transports/stdio.ts#L181) [clients/typescript/test/stdio.test.ts L75](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/test/stdio.test.ts#L75) [clients/typescript/aha-mcp.ts L368](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/aha-mcp.ts#L368) [clients/typescript/README.md L93](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/README.md#L93)

### The verifier test detects an unchanged package scheduled for mutation

With MUTATION_DIFF set, run gremlins inside selected packages that changed since the supplied commit. Skip unchanged selected packages.

internal/testquality/verify_mutation_test.go:86 creates model and depot in a real temporary repository. At :103 it modifies only model. Its literal expected command log at :109 requires one invocation inside internal/model and diff.relative=true. Removing just the unchanged-package continue at scripts/verify.sh:335 made the existing test fail with an extra internal/depot invocation. Reordering two equivalent git diff options left the same test green.

Expected behavior comes from scripts/verify.sh:31 describes the user-facing selection rule. scripts/verify.sh:313 explains why directory-relative paths matter and why an empty diff can start a whole-package run.

Retain the real Git fixture and command-recorder assertion for changed-package selection. Its output distinguishes the costly scheduling fault from an equivalent shell implementation. The substitutes exercise the verifier's dispatch decision, with no mutation engine execution.

History comparison — no finding — November 26 aha-01 concerned offline R2 helper checks omitted by a standard runner. The selected mutation-verifier test is an ordinary Go test that the default CI entry point includes. The two November 29 findings concerned client recovery.

Evidence classification — retained, positive control.

[internal/testquality/verify_mutation_test.go L86](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/internal/testquality/verify_mutation_test.go#L86) [scripts/verify.sh L31](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/verify.sh#L31) [scripts/verify.sh L313](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/verify.sh#L313) [scripts/verify.sh L335](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/verify.sh#L335)

## Executed checks

**Baseline** — Exit 0. tsc --noEmit passed. The runtime reported 13 passed, zero failed and zero skipped.

```text
From the audit root, python3 evidence/public/aha/replay.py ts-tier (bash scripts/verify.sh ts in a clean copy with the cached 5.9.3 compiler).
```

**Baseline** — Exit 0. All 13 tests passed directly against the pinned sources.

```text
From sources/aha, node --experimental-strip-types --test clients/typescript/test/stdio.test.ts.
```

**Baseline** — Exit 0. The selected official Python SDK test passed, with zero skipped. It negotiated through a child process and exercised echo, add and the fail tool.

```text
From the audit root, python3 evidence/public/aha/replay.py python-reference (AHA_REF_SERVER selects the repository's Python reference).
```

**Control** — Exit 0 on the frozen client. After a successful 17-session response, ending stdout rejected two pending status calls with AhaMcpError and transport_closed.

```text
From the audit root, python3 evidence/public/aha/replay.py stream-end.
```

**Fault** — Exit 1 on the same unmodified client. PassThrough.destroy with a controlled EIO emitted a real stream error. Both pending calls rejected with raw Error/EIO, failing the README-derived class/code assertion.

```text
From the audit root, python3 evidence/public/aha/replay.py stream-error.
```

**Control** — Exit 0. A disposable copy translated the stdout error into AhaMcpError with transport_closed and the original message. Both pending public calls met the same oracle.

```text
From the audit root, python3 evidence/public/aha/replay.py stream-correction.
```

**Baseline** — Exit 0. One named native Go test passed. The fixture supplied two packages and changed one.

```text
From the audit root, python3 evidence/public/aha/replay.py go-baseline. Runs go test -count=1 -v -run '^TestVerifyMutationDiffRunsInsideChangedPackagesOnly$' verify_mutation_test.go infrastructure_isolation_test.go from the scratch internal/testquality directory.
```

**Fault** — Exit 1. Removing the skip for an unchanged package added gremlins [/internal/depot/ diff.relative=true] to the call log. The unchanged existing assertion failed at verify_mutation_test.go:112.

```text
From the audit root, python3 evidence/public/aha/replay.py go-extra-package.
```

**Allowed** — Exit 0. Reordering --merge-base and --quiet preserved the changed-package decision. The same native test passed.

```text
From the audit root, python3 evidence/public/aha/replay.py go-allowed.
```

## Invariant owner and independent checks

connectStdio owns pending-call registration, removal and terminal event handlers (clients/typescript/transports/stdio.ts:177, :196, :208 and :214). Have both stdout terminal handlers create the documented transport error through one boundary before draining pending calls. Numeric JSON-RPC errors and tool-reported errors originate from separate decoded inputs at :198 and :154, and keep their own mappings and tests. The host owns process respawn. Git determines changed paths at run time, so the independent real Git fixture remains the appropriate check for verifier selection.

## Proposed pull requests

### Create · Preserve transport_closed for pending stdio calls on stream errors

The TypeScript stdio transport owns terminal-event translation. Accept when both pending calls on a genuine Node error event receive AhaMcpError with transport_closed, the EOF case still passes and the existing wire-error and SDK conformance checks stay green. Preserve the underlying diagnostic for callers.

All four open PR heads and changed paths were verified. #28 updates action versions, #25 edits workflow triggers, #19 adds a trajectory interchange design document, and #18 adds adapter fixture version coverage. None changes the TypeScript stdio transport or its tests.

## Limits

- The stream failure uses a controlled EIO delivered by a real Node stream after a successful handshake. Timing, OS pipe error frequency, calls submitted after closure and process respawn were outside this witness.
- The cross-SDK execution here used Python mcp 1.29.0. The Go and TypeScript reference legs and the complete CI workflow have hosted receipts at the pin only.
- The local Go result is a two-file selection of one repository test, not a run of the internal/testquality package. The real gremlins engine and its mutation scores were outside scope.

## Tooling observation

For transport audits, enumerate the event callbacks actually retained by the unit fixture and compare them with the documented failure channels. A real PassThrough let the same pending-call assertion discriminate EOF from a stream error despite 13 green client tests and a green SDK reference leg.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [agents.md](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/agents.md) | `7513243ae5a994f4f4e38421b7771d3a330823fb` |
| [CLAUDE.md](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/CLAUDE.md) | `805488eb688d5b0be72b5a52f1f0aa32bf814d1c` |
| [.github/workflows/ci.yml](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/.github/workflows/ci.yml) | `1cc0b5c7bdbc5c003116bad8087b7d356a51e7fc` |
| [Makefile](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/Makefile) | `7c6b85361473915518cc95d59ed685edc0c1b84d` |
| [go.mod](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/go.mod) | `a67df235480231ef7e4930d2fa8aa87db73e134d` |
| [scripts/verify.sh](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/verify.sh) | `5a6286e8b29dd3a9e8e42fe5b3f1d2ebc1aa3c4d` |
| [clients/typescript/README.md](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/README.md) | `012ac5c25a19c117cd62ef547374fd41b5be7448` |
| [clients/typescript/package.json](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/package.json) | `8e4f677d345bc776ef0294a38430eab7851de479` |
| [clients/typescript/tsconfig.json](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/tsconfig.json) | `60a2258b199580144bec2cbe4f73dfecd5a20071` |
| [clients/typescript/aha-mcp.ts](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/aha-mcp.ts) | `51333b7ab3cd887f0dc217d0b7c5500b7e52f729` |
| [clients/typescript/transports/stdio.ts](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/transports/stdio.ts) | `d059eacc9816037891cbdcd81f9547b5e89f3912` |
| [clients/typescript/transports/http.ts](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/transports/http.ts) | `6cc94a58b51b41688d59715b307f2d912fcecec5` |
| [clients/typescript/test/stdio.test.ts](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/test/stdio.test.ts) | `53d30d7150056beb0536f2bb85a61a770134790c` |
| [clients/typescript/test/stdio.conformance.test.ts](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/clients/typescript/test/stdio.conformance.test.ts) | `97614bb8062a5bc7cea49782755b1e8c96a0d688` |
| [scripts/mcp-conformance/requirements.txt](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/mcp-conformance/requirements.txt) | `c17edfe027bb5b052fd591376e433811f9ec702b` |
| [scripts/mcp-conformance/REFERENCE.md](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/mcp-conformance/REFERENCE.md) | `48933587fad4e3701a6b4e6636c7ad4379d52ec5` |
| [scripts/mcp-conformance/reference_server.py](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/mcp-conformance/reference_server.py) | `369680dbe8559ab43780471ca78a9a7f0c39dda7` |
| [scripts/mcp-conformance/reference_server.ts](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/scripts/mcp-conformance/reference_server.ts) | `14b4121820096ba30d3fad3eb0be572ed959c0c9` |
| [cmd/aha-ref-mcp/main.go](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/cmd/aha-ref-mcp/main.go) | `9c535a374f6f179d9abe03b9b44ee715fb9aee30` |
| [internal/testquality/verify_mutation_test.go](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/internal/testquality/verify_mutation_test.go) | `1be45a0ef2ddba84eefc4e9b8e9810351762db45` |
| [internal/testquality/infrastructure_isolation_test.go](https://github.com/adewale/aha/blob/c05999c22d7e847b491384c30c1f581e78699735/internal/testquality/infrastructure_isolation_test.go) | `c0dd9986617183a077a9c0ed6e1ebe12a765bf74` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [client.txt](../evidence/aha/client.txt) | `8c2b182de0e069f51d8cb0937b26f871dc603b5890ab5d56e5eb87b40ab6294c` |
| [go-allowed.txt](../evidence/aha/go-allowed.txt) | `efd22686ebd857a58cc7f425c47b0b939bc33315c984f2723fc2b3e158f528ea` |
| [go-baseline.txt](../evidence/aha/go-baseline.txt) | `b04ccc416e7d9b9c40640af9647ba84dfe1ed3aa0b9c5760c5ae313cfac24a09` |
| [go-extra-package.txt](../evidence/aha/go-extra-package.txt) | `675d9b772e05ea39b33641610c5f99456f96cdab562cb16724f9f0bcf5ca1785` |
| [python-reference.txt](../evidence/aha/python-reference.txt) | `75b2a7e0dc84475dcffe1278929a468aceb44b53f44dbeb91855cf5a77b251ac` |
| [replay.py](../evidence/aha/replay.py) | `d44a6147e389aca136c6b61807afed0216d313bb9c1c64814faf04ac814afeb2` |
| [stdio-stream.mjs](../evidence/aha/stdio-stream.mjs) | `e06c09f7de6d7e31a588dd3df3f1e2cd02119a3459edcb1f89b9d0ebb16c3132` |
| [stream-correction.txt](../evidence/aha/stream-correction.txt) | `b1f8d08d95a457395e1f51fb355fdab276591b48545af1465f42be0154b1038b` |
| [stream-end.txt](../evidence/aha/stream-end.txt) | `dfa9b624bdd7d8271342e0cc9e1529702428416afd3e23c619124eebb41d4326` |
| [stream-error.txt](../evidence/aha/stream-error.txt) | `c6c0e6093bd053645772ae32d8d03bf08a320b9af2223d3e228281356150385d` |
| [ts-tier.txt](../evidence/aha/ts-tier.txt) | `307fa46ab18168ba37604e5c87be83088c77f36f6b0e6a68637f93dc6b244699` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-go, actions/setup-node, actions/setup-python, astral-sh/setup-uv - Update #1733009183](https://github.com/adewale/aha/actions/runs/45860047461) | dynamic | success |
| [github_actions in /. - Update #1733009084](https://github.com/adewale/aha/actions/runs/45860041137) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-go, actions/setup-node, actions/setup-python, astral-sh/setup-uv - Update #1716852845](https://github.com/adewale/aha/actions/runs/44567631851) | dynamic | success |
| [github_actions in /. - Update #1716852724](https://github.com/adewale/aha/actions/runs/44567624642) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-go, actions/setup-node, actions/setup-python, astral-sh/setup-uv - Update #1698739027](https://github.com/adewale/aha/actions/runs/43260204058) | dynamic | success |
| [github_actions in /. - Update #1698738934](https://github.com/adewale/aha/actions/runs/43260198453) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-go, actions/setup-node, actions/setup-python, astral-sh/setup-uv - Update #1683527335](https://github.com/adewale/aha/actions/runs/42065859588) | dynamic | success |
| [github_actions in /. - Update #1683527291](https://github.com/adewale/aha/actions/runs/42065853414) | dynamic | success |
| [github_actions in /. - Update #1683218255](https://github.com/adewale/aha/actions/runs/42037191379) | dynamic | success |
| [github_actions in /. - Update #1683218208](https://github.com/adewale/aha/actions/runs/42037186053) | dynamic | success |
| [Ruff](https://github.com/adewale/aha/actions/runs/42037175111) | push | success |
| [Action pinning](https://github.com/adewale/aha/actions/runs/42037175165) | push | success |
| [ci](https://github.com/adewale/aha/actions/runs/42037175523) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#22 Verification and test audit: require all MCP conformance legs, bidirectional fuzz guard, strict corpora, and stronger append-only, ambient-time and depot no-delete gates](https://github.com/adewale/aha/pull/22) | `scripts/verify.sh`, `internal/testquality/verify_mutation_test.go` |
| [#21 Run every native fuzz target in CI](https://github.com/adewale/aha/pull/21) | `scripts/verify.sh` |
| [#14 Harden R2 publication, corpus rebuild, progress, and error boundaries](https://github.com/adewale/aha/pull/14) | `scripts/verify.sh` |
| [#3 MCP server, code-mode TS client, and hardened dashboard — six-SDK conformance](https://github.com/adewale/aha/pull/3) | `clients/typescript/test/stdio.conformance.test.ts` |
| [#9 feat: add error-cluster analysis for skill discovery](https://github.com/adewale/aha/pull/9) | `scripts/verify.sh` |
| [#16 Define aha 0.2 Archive/Workspace lifecycle and compatibility boundaries](https://github.com/adewale/aha/pull/16) | `scripts/verify.sh` |
| [#15 Make depot pull preflight side-effect free](https://github.com/adewale/aha/pull/15) | `scripts/verify.sh` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#28 build(deps): bump the github-actions group with 5 updates](https://github.com/adewale/aha/pull/28) | 2 |
| [#25 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/aha/pull/25) | 2 |
| [#19 Trajectory interop spec: importer and exporter design](https://github.com/adewale/aha/pull/19) | 1 |
| [#18 Add source version audit to track adapter fixture coverage](https://github.com/adewale/aha/pull/18) | 28 |
