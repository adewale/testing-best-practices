# adewale/python-workers-issues

The repository maintains its own pytest Results section. With one passing test and one fixture setup error, that section listed only the pass. A focused strict unexpected pass also lost its maintenance message. Pytest’s own output and exit code reported both failures correctly. One change to the reporter addressed both cases in a scratch copy.

Frozen default branch `main` at [`d859dd5e2e6b`](https://github.com/adewale/python-workers-issues/tree/d859dd5e2e6b1b54d130e0e93736caf49c753e09).

## Reviewed scope

The 34-blob tree contains four issue projects, six pytest tests in one module, a shared fixture/reporter module and three GitHub workflows. Reviewed the root pytest contract, local/deployed selection and report rendering. Collected the six original tests, then exercised the original reporter under native pytest with controlled local outcomes. One selection used the original synchronous-HTTP test with an unavailable scratch-file fixture. Its body did not run.

**Default-branch pytest** — .github/workflows/ci.yml:5 selects main pushes and PRs targeting main. The test job prepares the example directories and runs uv run pytest -vv at .github/workflows/ci.yml:38.

The exact-SHA test job 127280043568 succeeded on November 5 (run 42037700965). Its retained CI transcript records six collected, two passed, one xfailed and three skipped. The latest sampled main run on November 30 was scheduled Semgrep, a separate job.

**Local reporter controls** — Native pytest 9.0.2 loaded tests/conftest.py:33 and the active_issue marker at tests/test_examples.py:24. Run the saved report_controls.py from the audit root with PYTHONPATH=/tmp/planet-cf-assess-6401cafd/deps /usr/bin/python3 -B evidence/public/python-workers-issues/report_controls.py.

Six native invocations exercised the pinned hook, including collection of the original tests, and three repeated selected cases with a scratch repair. All nine matched their recorded exits and Results text. The wrapper exited 0.

**Opt-in deployed cases** — tests/conftest.py:285 resolves the optional remote fixture and tests/conftest.py:309 skips it without a target.

The November 5 exact-SHA test transcript records three skips for the unavailable deployed fixture. This review exercised only local reporting.

## Findings and retained proof

### A fixture setup error disappears from a mixed Results section

A failed test prerequisite must remain visible alongside successful tests in the repository’s Results summary.

tests/conftest.py:35 reads only xfailed, passed and failed. Pytest records fixture exceptions in error. The original test_5_sync_http_libraries at tests/test_examples.py:103 requested a scratch fixture whose input file was missing. With one passing neighbor, pytest printed ERROR at setup of test_5_sync_http_libraries, counted one error and exited 1. The custom Results section showed only PASSED test_healthy. The real dev-server fixture can raise during setup at tests/conftest.py:166 and tests/conftest.py:176.

Expected behavior comes from README.md:20 presents the Results section as the test-run summary. tests/test_examples.py:17 describes a failing prerequisite as a normal failure. Pytest independently reports the affected test and phase when its fixture raises.

Report pytest’s error outcomes with the affected test and phase. The scratch change added ERROR test_5_sync_http_libraries (setup) to this mixed run while preserving exit 1.

History comparison — related mechanism — the November 29 section “a focused strict XPASS loses its maintenance summary” observed the same renderer returning early on a failed-only selection. Here a passing neighbor opens the section, and the fixture error is still missing because pytest stores it separately. Merged PR #3 introduced the strict reporting convention. November 26 python-workers-issues-01 through -03 concerned decisions inside issue checks.

Evidence classification — witnessed, product behavior.

[tests/test_examples.py L17](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L17) [tests/test_examples.py L103](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L103) [tests/conftest.py L35](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L35) [tests/conftest.py L166](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L166) [tests/conftest.py L176](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L176) [README.md L20](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/README.md#L20)

### An isolated strict unexpected pass omits the maintenance message

An active check that starts passing prompts a maintainer to review the issue’s status, including when they select that check alone.

tests/conftest.py:38 returns when both xfailed and passed are empty. A local case using the original active_issue marker completed normally. Alone it produced [XPASS(strict)] and exit 1 with no Results section. The same case alongside a pass reached the renderer and printed NOT REPRODUCED with the maintenance instruction.

Expected behavior comes from README.md:22 documents a strict unexpected pass as the signal to move an issue to Resolved Issues. tests/conftest.py:49 supplies the corresponding NOT REPRODUCED message.

Include failed outcomes when deciding whether to display Results. The scratch change restored the focused message and preserved exit 1.

History comparison — known replay — November 29, “a focused strict XPASS loses its maintenance summary,” at the same revision. November 23 PR #3 records the merged strict marker and message. November 26 retained the strict gate while addressing individual classifiers. This review repeated the reporter outcome using a local arithmetic example.

Evidence classification — witnessed, product behavior.

[tests/conftest.py L49](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L49) [tests/conftest.py L38](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py#L38) [README.md L22](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/README.md#L22)

### The strict marker distinguishes expected outcomes from unrelated exceptions

Only the designated exception confirms an active issue. An unrelated exception remains a failure, and normal completion of a still-marked check fails as a strict unexpected pass.

The original marker classified the locally raised designated exception as XFAIL and printed CONFIRMED beside a passing neighbor (exit 0). Reversing their collection order preserved both labels and exit 0. A ValueError and a strict unexpected pass beside a passing neighbor produced distinct FAILED and NOT REPRODUCED rows and exit 1.

Expected behavior comes from tests/test_examples.py:10 documents these three outcomes, and tests/test_examples.py:25 restricts the marker to PlatformBugReproduced.

Retain the marker’s exception restriction, strictness and native exit behavior while changing the Results reporter.

History comparison — no finding — the November 23 catalogue’s merged PR #3 and November 26 retained_good_tests describe the same strict marker. Local controls support that earlier decision.

Evidence classification — retained, positive control.

[tests/test_examples.py L10](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L10) [tests/test_examples.py L25](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py#L25)

## Executed checks

**Baseline** — Exit 0, six repository tests collected. The fixture bodies did not execute.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-collection --collect-only tests/test_examples.py
```

**Baseline** — Exit 0, one passed and one xfailed. Results identified both PASSED and CONFIRMED.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-healthy-and-confirmed tests/report_cases.py::test_healthy tests/report_cases.py::test_confirmed
```

**Allowed** — Exit 0 with the same two Results labels after reversing the case order.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-allowed-reordering tests/report_cases.py::test_confirmed tests/report_cases.py::test_healthy
```

**Control** — Exit 1, two failed and one passed. Results distinguished an unrelated ValueError (FAILED) from a strict unexpected pass (NOT REPRODUCED).

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-mixed-failures tests/report_cases.py::test_healthy tests/report_cases.py::test_resolved tests/report_cases.py::test_other_failure
```

**Fault** — Exit 1 with [XPASS(strict)] in native output. No project Results section appeared.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-strict-xpass-alone tests/report_cases.py::test_resolved
```

**Fault** — Exit 1, one pass and one setup error in pytest. The project Results section printed only the passing neighbor.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-fixture-error-with-pass tests/report_cases.py::test_healthy tests/fixture_case/issue_case.py::test_5_sync_http_libraries
```

**Control** — Scratch reporter, exit 1. Results printed NOT REPRODUCED and the issue-status instruction.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-repair-strict-xpass-alone tests/report_cases.py::test_resolved
```

**Control** — Scratch reporter, exit 1. Results identified the passing neighbor and the affected test’s setup error.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-repair-fixture-error-with-pass tests/report_cases.py::test_healthy tests/fixture_case/issue_case.py::test_5_sync_http_libraries
```

**Control** — Scratch reporter, exit 0. The pass and designated expected failure retained both original labels.

```text
/usr/bin/python3 -B -m pytest -q --color=no --tb=short -p no:cacheprovider --basetemp=.tmp-repair-healthy-and-confirmed tests/report_cases.py::test_healthy tests/report_cases.py::test_confirmed
```

## Invariant owner and independent checks

Pytest creates the phase reports and determines process status. The shared terminal hook is the single owner of the repository’s additional Results text. It can render failure and error records directly, including pytest’s phase field. Keep the independent strict marker that assigns meaning to the designated exception and the actual runtime tests that collect platform evidence.

## Proposed pull requests

### Create · Report fixture errors and focused failures in the pytest Results summary

Update the existing terminal hook and add focused reporter regressions. A lone strict unexpected pass must print the maintenance instruction. A missing fixture beside a pass must identify the affected test and setup phase. Preserve native exit 1 for both and exit 0 for a designated expected failure with a pass.

Open PR #7, verified at 94d703e65a5e6402667476ae52912167ee161ede, updates checkout and setup-uv pins in .github/workflows/ci.yml and .github/workflows/semgrep.yml. Its two-file scope excludes the reporter. The related strict-marker change in PR #3 already merged.

## Limits

- The local controls used Python 3.13.5 and the locked pytest 9.0.2 (uv.lock:196). Collection imported system requests 2.32.3 versus the locked 2.32.5 at uv.lock:281. No HTTP call ran.
- Worker behavior, integration setup, deployed examples and the static-analysis jobs were outside this local execution sample. The scratch repair was checked for the observed setup error, strict unexpected pass and healthy/expected-failure controls.

## Tooling observation

When reviewing a pytest reporter, compare its section with pytest’s test name, phase and exit status. Pair an isolated failure with a fixture error beside a passing neighbor. The first case tests whether the section opens and the second tests whether its rows include fixture errors.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/README.md) | `562289df8d1ed7d60b8a58bf4271aef019866252` |
| [.github/workflows/ci.yml](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/.github/workflows/ci.yml) | `2c150bd573ba9e692c961e0df8d689c88637892a` |
| [pyproject.toml](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/pyproject.toml) | `febac14d1f52c916fcebdc148dbf48100d6a2ff5` |
| [uv.lock](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/uv.lock) | `0e093cf6647b782c70cc1603e0008fe0c426ae13` |
| [tests/conftest.py](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/conftest.py) | `233ec9b90d6033c1788ab9b0f68f90ba3a353bf9` |
| [tests/test_examples.py](https://github.com/adewale/python-workers-issues/blob/d859dd5e2e6b1b54d130e0e93736caf49c753e09/tests/test_examples.py) | `c1af7192db4ebc214fe937e5e599f6604c867b60` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [observations.json](../evidence/python-workers-issues/observations.json) | `8f800be50f6bdd7c878389d1c9a5d8422887ff5227475e2659ab75005990b3ea` |
| [report_controls.py](../evidence/python-workers-issues/report_controls.py) | `005908a9dfdf343f6d2ccd469ad200bce3b7c55d66d02d31661825bd6d40e4ff` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/46366802663) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/46230955443) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/46117041352) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/45955244455) | schedule | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv - Update #1733166954](https://github.com/adewale/python-workers-issues/actions/runs/45875676346) | dynamic | success |
| [github_actions in /. - Update #1733166850](https://github.com/adewale/python-workers-issues/actions/runs/45875673562) | dynamic | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/45772312777) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/45566502251) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/45357908350) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/45121105893) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/44989119094) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/44872677198) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/44684172813) | schedule | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv - Update #1717015729](https://github.com/adewale/python-workers-issues/actions/runs/44587549091) | dynamic | success |
| [github_actions in /. - Update #1717015556](https://github.com/adewale/python-workers-issues/actions/runs/44587542821) | dynamic | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/44469978256) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/44248929249) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/44033998425) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/43807367148) | schedule | success |
| [Semgrep config](https://github.com/adewale/python-workers-issues/actions/runs/43679291637) | schedule | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Upgrade Ruff to 0.16.0 and make Workers CI reliable](https://github.com/adewale/python-workers-issues/pull/2) | `tests/conftest.py`, `tests/test_examples.py` |
| [#3 Strict known-bug tests, issue 2 byte oracle, issue 4 fastapi<0.142 pin, pre-commit hooks in CI](https://github.com/adewale/python-workers-issues/pull/3) | `tests/conftest.py`, `tests/test_examples.py` |
| [#4 Test audit: unbreak main (pin fastapi below 0.142), byte-level issue 2 oracle, wire-level issue 5 oracle](https://github.com/adewale/python-workers-issues/pull/4) | `tests/test_examples.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#7 Bump the github-actions group with 2 updates](https://github.com/adewale/python-workers-issues/pull/7) | 2 |
