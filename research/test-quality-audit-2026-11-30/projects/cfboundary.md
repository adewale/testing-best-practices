# adewale/cfboundary

At the frozen revision, the stream iterator frees its JavaScript reader when a caller reads one chunk and explicitly closes it. All 27 local CPython tests and 13 real-Pyodide tests still passed a scratch implementation that left the stream locked on that path. One real-runtime lifecycle assertion detects the regression.

Frozen default branch `main` at [`d3d62fff0b21`](https://github.com/adewale/cfboundary/tree/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90).

## Reviewed scope

The frozen tree contains 49 files. Its 13 files under tests/ comprise seven top-level pytest modules, conftest.py, one live E2E module and four Pyodide files. The review followed the public stream_r2_body iterator from its export through the CPython and real-Pyodide callers, covering exhaustion, read failure and explicit close while suspended. The deployed Worker and application consumers were outside this sample.

**CPython unit, fake-runtime and property tests** — CI / python runs on pushes to main and pull requests. .github/workflows/ci.yml:40 invokes pytest with branch coverage and a 100% threshold. This audit selected all seven top-level modules under the repository's pytest configuration.

The frozen SHA and latest captured main CI push share run 42037314316. The python job 127278700449 succeeded on November 5. Locally, CPython 3.12.14 passed 27 cases with 119 statements and 58 branches covered on the baseline. Test doubles are excluded from that denominator at pyproject.toml:59.

**Real Pyodide in Node** — The same python job runs npm test --prefix tests/pyodide at .github/workflows/ci.yml:54. The runner mounts the checkout, discovers check_* functions and awaits them at tests/pyodide/run_real_pyodide.test.mjs:23.

Exact-SHA python job 127278700449 succeeded. Local Pyodide 0.28.3 passed all 12 runtime checks and the discovery check. The explicit-close probe was run separately after the unchanged suite.

**Deployed Worker** — Manual workflow_dispatch takes a deployed URL and runs pytest tests/e2e at .github/workflows/e2e.yml:24.

The bounded exact-SHA and recent main-run records contain no Live E2E receipt. Provider behavior was outside local execution.

## Findings and retained proof

### An explicitly closed stream can retain its reader without failing the suites

After a caller receives a chunk and awaits aclose() on the stream_r2_body iterator, the same underlying ReadableStream is available to acquire a reader again.

tests/test_core.py:104 and tests/pyodide/real_runtime_checks.py:151 exhaust the iterator. The failure at tests/test_core.py:111 arises from read() before any yield. Moving cleanup into the ordinary exception and success paths left both suites green, including 100% measured coverage. The added real-Pyodide probe read b'A', awaited aclose(), observed locked=true and exited 1. The frozen implementation and a scoped ExitStack both reported locked=false and allowed a new reader.

Expected behavior comes from README.md:26 lists the public iterator. cfboundary/ffi/core.py:158 acquires the reader, yields at line 166 and releases ownership at line 168. tests/test_core.py:102 records the existing cleanup obligation on exhaustion and read failure. The independent Web Streams control observed locked=true on acquisition, locked=false after release and successful reacquisition on a partially read stream.

Add the explicit-close assertion beside the real stream fixture in tests/pyodide/real_runtime_checks.py:144. Assert the released state and successful reacquisition without requiring cleanup to use a particular Python construct.

History comparison — related mechanism. The November 23 catalogue records the read-error cleanup repair in PR #3, included by merged PR #2. November 26 retained_good_tests identifies the same reader and real-stream tests for order, exhaustion and read failure. Explicit consumer close while suspended is a different transition. November 29 reviewed fake-runtime restoration and example configuration.

Evidence classification — witnessed, missed fault.

[tests/pyodide/real_runtime_checks.py L151](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/pyodide/real_runtime_checks.py#L151) [cfboundary/ffi/core.py L158](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/ffi/core.py#L158) [tests/test_core.py L102](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_core.py#L102) [tests/test_core.py L104](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_core.py#L104) [tests/test_core.py L111](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_core.py#L111) [README.md L26](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/README.md#L26)

### Keep the read-error and chunk-order assertions

The buffered helper and streaming iterator release their reader after an ordinary read failure and propagate the error. Normal streaming preserves the order and boundaries of yielded chunks.

tests/test_core.py:97 and tests/test_core.py:111 assert the propagated error and inspect the reader's release flag. tests/pyodide/real_runtime_checks.py:152 checks both exact byte chunks. These assertions passed on the frozen source and the scoped-cleanup implementation.

Expected behavior comes from The throwing reader at tests/test_core.py:65 supplies a fixed RuntimeError. The real stream at tests/pyodide/real_runtime_checks.py:145 enqueues [1, 2] and [3] as distinct chunks.

Keep the controlled failure fixture and real-runtime byte assertions alongside the explicit-close case.

History comparison — no finding. These are the returning and failing stream checks from PR #3 as integrated by PR #2. The November 26 retained_good_tests section names these exact tests and their distinct obligations.

Evidence classification — retained, positive control.

[tests/pyodide/real_runtime_checks.py L145](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/pyodide/real_runtime_checks.py#L145) [tests/pyodide/real_runtime_checks.py L152](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/pyodide/real_runtime_checks.py#L152) [tests/test_core.py L111](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_core.py#L111) [tests/test_core.py L65](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_core.py#L65) [tests/test_core.py L97](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_core.py#L97)

## Executed checks

**Baseline** — Fresh pinned copy. Pytest passed 27 with 100% measured coverage, exit 0. npm test passed 13, exit 0. The separately selected explicit-close probe observed b'A', locked_before_close=True and locked_after_close=False, reacquired a reader and exited 0.

```text
From the audit root, python3 evidence/public/cfboundary/replay.py baseline
```

**Fault** — Scratch-only cleanup on normal completion and except Exception. Pytest passed 27 with 100% measured coverage, exit 0. npm test passed 13, exit 0. The new probe reported locked_after_close=True and exited 1 with 'explicit aclose left the ReadableStream locked'. The replay driver exited 0 after verifying those child statuses.

```text
From the audit root, python3 evidence/public/cfboundary/replay.py fault
```

**Allowed** — Using ExitStack.callback(reader.releaseLock) in the owning scope preserved ordinary completion, errors and explicit close. Pytest passed 27 with 100% measured coverage, npm test passed 13, and the added probe observed locked_after_close=False and reacquired a reader. Each command exited 0.

```text
From the audit root, python3 evidence/public/cfboundary/replay.py allowed
```

**Control** — The platform API alone read A, released the reader and reacquired a reader for the same two-chunk stream. Exit 0.

```text
From the audit root, node evidence/public/cfboundary/readable-stream-control.mjs
```

## Invariant owner and independent checks

stream_r2_body owns the reader from getReader() until generator exit at cfboundary/ffi/core.py:158. The existing try/finally covers normal exhaustion, a read error and GeneratorExit from aclose(). A scoped cleanup callback is interchangeable for this contract. The JavaScript stream's public lock and ability to acquire a new reader provide an independent observation across the language boundary.

## Proposed pull requests

### Create · Test reader release after closing a partially consumed stream

Add one check in the existing real-Pyodide stream tests. Read one of two queued chunks, explicitly close the iterator, then verify the stream is unlocked and a new reader can be acquired. The pinned implementation and alternate cleanup pass, while the ordinary-success-and-error-only refactor fails.

Verified frozen PR heads #4 (84ebc107cdce3af26b8fbbf40e326bc31c5a9c68) and #7 (d43e1911373025976e925b4bd0522f21350c0e40) have complete path lists. #4 changes CI triggers in ci.yml. #7 updates action versions in ci.yml and e2e.yml. Both are workflow-only.

## Limits

- Local Pyodide 0.28.3 used Node 24.22.3. Hosted CI selects Node 22 at .github/workflows/ci.yml:48. The lifecycle check covers an explicit awaited close after a successful first read. Task cancellation, garbage collection and deployed R2 behavior were outside the sample.

## Tooling observation

The state-transition guidance could call out explicit closing at a generator's suspended yield. Exhaustion and a raised read error can cover every measured line and branch while leaving that caller-owned transition untested.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/.github/workflows/ci.yml) | `eed418434f11f86cba8e6528b8a9182062014bfa` |
| [.github/workflows/e2e.yml](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/.github/workflows/e2e.yml) | `a41f775b85ebd6dc7fde093ca99df40b4e54a8ab` |
| [CONTRIBUTING.md](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/CONTRIBUTING.md) | `b3848abef6686fcc730351af1bceae5accc45bcf` |
| [README.md](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/README.md) | `b2782420237d97061925ca8bbc60e357a56504a0` |
| [cfboundary/__init__.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/__init__.py) | `bbff3cbc0f3cdbd2512f8f4e5c75bb8fecfe0305` |
| [cfboundary/ffi/__init__.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/ffi/__init__.py) | `efb90b24b2eb0ac0571fe0c888e0dbb8626b0cf0` |
| [cfboundary/ffi/core.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/ffi/core.py) | `941938cd87448ed1e77de602cb3e4be0726e9f45` |
| [cfboundary/testing/__init__.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/testing/__init__.py) | `17b82f4be2878f26b8366ea718b853d97b6c43ec` |
| [cfboundary/testing/fakes.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/cfboundary/testing/fakes.py) | `91fe2cc808074db7beb65468d824d5b4918f0205` |
| [docs/compatibility-matrix.md](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/docs/compatibility-matrix.md) | `5dd0da1f905c514378c82608cb9d16e335625dde` |
| [docs/testing.md](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/docs/testing.md) | `499e5e2c12cef800513cfa8b8c00174484317650` |
| [pyproject.toml](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/pyproject.toml) | `90d66a63a67a54d8a5c9755cf7c55dc327c1587d` |
| [tests/conftest.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/conftest.py) | `cdb52b58b6d04dd2be9a53c870d0a7ebec6842f5` |
| [tests/pyodide/package-lock.json](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/pyodide/package-lock.json) | `f758134f01305012155d26a33ccab9ff2960e3fe` |
| [tests/pyodide/package.json](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/pyodide/package.json) | `825ff50373f5ef3743493be1d79c02bd444005b0` |
| [tests/pyodide/real_runtime_checks.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/pyodide/real_runtime_checks.py) | `c0903f5b096be7522bd4a8d82248de9016020d78` |
| [tests/pyodide/run_real_pyodide.test.mjs](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/pyodide/run_real_pyodide.test.mjs) | `c26e0e6ce4174edbf8d94aba2cbc35f5e43d16a7` |
| [tests/test_conversion_edges.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_conversion_edges.py) | `e071e85203b23ef98bb01e7a6acd8426a0fcf5ad` |
| [tests/test_core.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_core.py) | `384317b501e3da216845c4a8d196af18df46ac7e` |
| [tests/test_fake_fidelity.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_fake_fidelity.py) | `a56dd93bddf4f42361b1ee4bb9a96c37942247e0` |
| [tests/test_ffi_matrix.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_ffi_matrix.py) | `350ace49c8082232fc6686bbf2041f2fc115bd15` |
| [tests/test_optional_imports.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_optional_imports.py) | `79079f7a8b2d6d22b300e6bc2881676073a77ed7` |
| [tests/test_runtime_config.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_runtime_config.py) | `23dab5f34301e024a2d65435bd924ac59b0c59cc` |
| [tests/test_surface_polish.py](https://github.com/adewale/cfboundary/blob/d3d62fff0b2157886d6e96d4042b3c4ee72e7b90/tests/test_surface_polish.py) | `bcbca4952888e27e25ee37747279aacc86da0abf` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [allowed.log](../evidence/cfboundary/allowed.log) | `748cad320035e3583eef543bd7d0f581841a1e317810b8265c766b8e9657cbdd` |
| [baseline.log](../evidence/cfboundary/baseline.log) | `c93538fd50a9214872668d582b4851e6f7d5dcb8c6b50b59e4b0a421a41e8acb` |
| [fault.log](../evidence/cfboundary/fault.log) | `2c3734efad29e0d716f5b4f74a7a4e1dca107ff30a7f2518460a9be709c6906a` |
| [opened-blobs.jsonl](../evidence/cfboundary/opened-blobs.jsonl) | `8b5bb60bf8843ae194135d42c259911ff0785de2df03421260c607d02386dc71` |
| [platform-control.log](../evidence/cfboundary/platform-control.log) | `f6f44a7e13976747ad3a336ad1097c71d2f51b35801e7e8eb933470d635ad566` |
| [readable-stream-control.mjs](../evidence/cfboundary/readable-stream-control.mjs) | `b8900f584942a47794c6d56402e02d5eadce9a710c6dd6d2c97f1819eea809e6` |
| [replay.py](../evidence/cfboundary/replay.py) | `ec9a9e40e4b314cf963321e50bf96da34a17bc16a323587c956a5db61a7ce2ed` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1732915940](https://github.com/adewale/cfboundary/actions/runs/45850492777) | dynamic | success |
| [github_actions in /. - Update #1732915783](https://github.com/adewale/cfboundary/actions/runs/45850485316) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1716761104](https://github.com/adewale/cfboundary/actions/runs/44556363599) | dynamic | success |
| [github_actions in /. - Update #1716761006](https://github.com/adewale/cfboundary/actions/runs/44556360151) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1698638628](https://github.com/adewale/cfboundary/actions/runs/43249336999) | dynamic | success |
| [github_actions in /. - Update #1698638512](https://github.com/adewale/cfboundary/actions/runs/43249331493) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1683430808](https://github.com/adewale/cfboundary/actions/runs/42056397842) | dynamic | success |
| [github_actions in /. - Update #1683430742](https://github.com/adewale/cfboundary/actions/runs/42056392284) | dynamic | success |
| [github_actions in /. - Update #1683219206](https://github.com/adewale/cfboundary/actions/runs/42037328456) | dynamic | success |
| [github_actions in /. - Update #1683219161](https://github.com/adewale/cfboundary/actions/runs/42037325150) | dynamic | success |
| [Action pinning](https://github.com/adewale/cfboundary/actions/runs/42037314260) | push | success |
| [CI](https://github.com/adewale/cfboundary/actions/runs/42037314316) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Test the FFI boundary in real Pyodide, make the fakes match it, and close untested boundary contracts](https://github.com/adewale/cfboundary/pull/2) | `tests/pyodide/real_runtime_checks.py` |
| [#3 Test audit: make the Pyodide fakes match real Pyodide and close untested boundary contracts](https://github.com/adewale/cfboundary/pull/3) | `tests/test_core.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#7 Bump the github-actions group with 3 updates](https://github.com/adewale/cfboundary/pull/7) | 2 |
| [#4 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/cfboundary/pull/4) | 1 |
