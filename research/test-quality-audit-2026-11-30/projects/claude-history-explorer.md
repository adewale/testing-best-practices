# adewale/claude-history-explorer

A zero tail limit prints every session or message. All 20 selected CLI tests passed on that revision. Nine session-list tests also passed when a scratch fault returned the newest session for --tail. Two sibling message-display tests caught the equivalent wrong-end selection.

Frozen default branch `main` at [`f663f6aabcc6`](https://github.com/adewale/claude-history-explorer/tree/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5).

## Reviewed scope

The frozen tree has 64 blobs, including ten Python test modules, five TypeScript .test.ts files and wrapped-website/test_decoder.mjs. The sample follows two documented CLI commands from project discovery and JSONL parsing to rendered session IDs or raw message content. It covers the sessions and show pytest classes and two positional display tests. The existing read-only filesystem test was inspected for its separate contract. Search, export, statistics, Wrapped, website and release behavior were outside the sample.

**Python CLI tests** — .github/workflows/ci.yml:58 runs uv run --locked pytest -q on main pushes, pull requests to main and manual runs. The matrix uses Python 3.10 and 3.13 on Ubuntu, macOS and Windows.

All six exact-revision Python checks succeeded in main push CI run 42037338474 on November 5. This was also the latest main CI run in the frozen branch history. Later November 26 Dependabot runs on the same SHA did dependency maintenance. Local Python 3.12.14 and pytest 9.0.1 passed the selected 9 sessions and 11 show tests.

**Synthetic CLI comparison** — The audit invokes the Click main entry registered in pyproject.toml:15. It substitutes only the projects-directory lookup and writes three temporary JSONL files with explicit dates and modification times.

Local only. Both commands passed the positive-limit and alternate-input checks. The zero-limit probe failed for both tail selections on the clean pinned source and passed after the isolated correction.

**Wrapped website** — .github/workflows/ci.yml:79 selects npm test from wrapped-website. The same job runs typecheck and lint.

The Wrapped website check succeeded on the exact revision in CI run 42037338474. The local audit did not execute this tier.

## Findings and retained proof

### A zero tail limit prints the entire session list or conversation

The accepted --limit value caps the number of sessions or messages displayed. With a maximum of zero the output contains zero records, whichever end is selected.

claude_history_explorer/cli.py:345 and claude_history_explorer/cli.py:401 use [-limit:] for the tail. At zero Python takes [0:]. With three real temporary files, sessions orchard -n 0 --tail listed idnew, idmid and idold below a header for three sessions, then reported 'Showing oldest 0 of 3 sessions'. show idnew --raw -n 0 --tail emitted the three message bodies alpha, bravo and charlie. Both CLI invocations exited 0, the independent comparison exited 1, and both head controls emitted zero records. A scratch guard applied at the two selections made the same comparison pass.

Expected behavior comes from README.md:80 and README.md:98 call --limit a maximum. The neighboring rows document --head and --tail. The Click options at claude_history_explorer/cli.py:311 and claude_history_explorer/cli.py:372 accept zero. The clean head controls for the same inputs produced empty selections.

Give zero an empty selection before parsing the selected files or rendering messages. Assert empty session rows and an empty raw message stream, and retain positive-limit checks for both directions.

History comparison — unmatched in reviewed history. The November 23 catalogue covers read-only and URL checks in #14/#15 and earlier CLI JSON assertions in #3. November 26 findings claude-history-explorer-01 through -04 address source-file output, Wrapped project naming, exported bytes and terminal width. The November 29 timeline and fingerprint sections cover Wrapped aggregation. None of those reviewed findings concerns a zero tail limit.

Evidence classification — witnessed, product behavior.

[claude_history_explorer/cli.py L311](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/cli.py#L311) [claude_history_explorer/cli.py L372](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/cli.py#L372) [claude_history_explorer/cli.py L345](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/cli.py#L345) [claude_history_explorer/cli.py L401](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/cli.py#L401) [README.md L80](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/README.md#L80) [README.md L98](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/README.md#L98)

### The session-list tests accept the newest session for --tail

For a nonempty project and --limit 1, the default selects its newest session and --tail selects its oldest session. The selected ID must agree with the direction shown to the user.

tests/test_cli_integration.py:285 and tests/test_cli_integration.py:295 use distinct paths but map every parse to the same mock session, then assert exit code 0. The positional tests at tests/test_cli_integration.py:1139 and tests/test_cli_integration.py:1149 also assert only that the command exits successfully. In a scratch copy, always taking [:limit] left all nine selected sessions tests green. For --tail -n 1 the CLI printed idnew and the unchanged footer said 'Showing oldest 1 of 3 sessions'. The row comparison expected idold and failed. The clean CLI produced idold.

Expected behavior comes from README.md:81 and README.md:82 document the two ends. Project.from_dir orders session files by decreasing modification time at claude_history_explorer/models.py:275. Three synthetic files have distinct modification times and session dates agreeing on newest, middle and oldest.

Exercise --head/default and --tail/-t with distinguishable session IDs. Assert the exact selected IDs and count through the CLI, allowing rendering changes outside those fields. Keep existing flag-parsing and read-only filesystem checks.

History comparison — related mechanism. November 26 claude-history-explorer-03 showed that a successful export and an existing file could mask missing output. November 23 #3 strengthened assertions on CLI JSON. Both precedents concern checking output contents, but their repaired assertions operate on exports and statistics. The reviewed history contains no matching session-ID selection repair.

Evidence classification — witnessed, missed fault.

[claude_history_explorer/models.py L275](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/models.py#L275) [tests/test_cli_integration.py L285](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py#L285) [tests/test_cli_integration.py L295](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py#L295) [tests/test_cli_integration.py L1139](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py#L1139) [tests/test_cli_integration.py L1149](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py#L1149) [README.md L81](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/README.md#L81) [README.md L82](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/README.md#L82)

### The show tests distinguish the last messages from the first

A positive tail limit displays trailing message content in both formatted and raw output.

With the same always-head fault at claude_history_explorer/cli.py:401, test_show_with_tail_flag failed its named-content check at tests/test_cli_integration.py:372, and test_show_tail_with_raw failed at tests/test_cli_integration.py:390. These were the two failures in the 11-test show class. Both passed on the pinned source and on the isolated zero-limit repair.

Expected behavior comes from README.md:98 and README.md:100 specify the message cap and last-message behavior. The four synthetic fixture messages at tests/test_cli_integration.py:71 distinguish the first pair from the final pair.

Retain both assertions for their distinct formatted and raw display paths. Their present evidence covers this wrong-end fault for a positive count. The zero-limit case needs its own empty-output assertion.

History comparison — no finding. The November 23 #14/#15 read-only coverage exercises the CLI against a real temporary history and preserves filesystem integrity. It serves a separate purpose from these message-content checks.

Evidence classification — retained, positive control.

[claude_history_explorer/cli.py L401](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/cli.py#L401) [tests/test_cli_integration.py L71](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py#L71) [tests/test_cli_integration.py L372](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py#L372) [tests/test_cli_integration.py L390](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py#L390) [README.md L98](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/README.md#L98) [README.md L100](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/README.md#L100)

## Executed checks

**Baseline** — Sessions 9 passed, exit 0. Show 11 passed, exit 0. The pinned positive-limit CLI comparison returned idnew/idold and alpha/charlie for head/tail, exit 0.

```text
From evidence/public/claude-history-explorer run python3 -B replay.py. The pinned child runs python3 -B -m pytest -p no:cacheprovider -q --tb=short on TestSessionsCommand and the two TestCriticalErrorPaths position tests, then separately on TestShowCommand in tests/test_cli_integration.py.
```

**Baseline** — All four CLI calls exited 0. Both heads returned zero records. Both tails returned all three records. The behavioral probe exited 1.

```text
python3 -B replay.py, pinned trial, --probe zero. Run sessions orchard -n 0 and show idnew --raw -n 0 with --head and --tail against the same generated project.
```

**Fault** — The session-list selection passed all 9 tests, exit 0. The show selection reported 2 failed and 9 passed, exit 1. The independent positive-count probe observed idnew for idold and alpha for charlie, exit 1. The fault happened to satisfy the zero-count probe, exit 0.

```text
python3 -B replay.py, always-head trial. In the isolated CLI copy select [:limit] for sessions and messages, rerun the same pytest selections, then --probe positive.
```

**Allowed** — The same four expected selections appeared. All four Click commands and the independent comparison exited 0.

```text
python3 -B replay.py, pinned trial, --probe allowed. Use --head and -t, reverse file creation order while preserving mtimes, and encode the same messages as supported text blocks with reordered JSON object keys.
```

**Control** — All 20 native checks passed. The positive and zero probes each exited 0. The replay driver, which verifies the expected exit of each child independently, exited 0.

```text
python3 -B replay.py, zero-repair trial. Enter the tail slice only for a nonzero count in both commands and rerun both selected classes and the positive and zero comparisons.
```

## Invariant owner and independent checks

Project.from_dir supplies the files in newest-first order (claude_history_explorer/models.py:275), and parse_session preserves message order as it appends parsed records (claude_history_explorer/parser.py:76). The two CLI commands own the bounded selection before rendering. Defining zero as an empty selection there prevents excess rows for both output formats. Keep independent ID/content checks at the CLI and the real filesystem preservation assertion at tests/test_history.py:617.

## Proposed pull requests

### Create · Honor a zero tail limit and assert which CLI rows are displayed

Group the two CLI selectors and their tests in one change. With three distinguishable records, require zero rows for a zero cap and exact newest/oldest or first/last output for a positive cap. The session test should fail if --tail takes the head. Preserve the two show tests that already detect that mistake.

The only open PR, #18, updates four GitHub Actions references. Its verified head e97fd2baae30c5ce7108de1e80eb82852e6e718b changes only .github/workflows/ci.yml. The recorded file list is complete.

## Limits

- Local execution used Python 3.12.14 and previously available packages copied into isolated trials. The six hosted Python matrix jobs ran on 3.10 and 3.13. The full Python suite and the website suite were not rerun locally.
- The comparison used synthetic local histories, positive counts and zero. It does not establish a policy for negative counts, both direction flags together or equal file modification times.

## Tooling observation

Keep the CLI exit code and the content comparison exit code as separate fields in receipts. Here both commands returned success while displaying three records beyond the cap. Applying the same wrong-end fault to the sibling commands also identified precisely which selected assertions caught it.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/.github/workflows/ci.yml) | `fdf5aed2347a2c919f6a320c1a0217698cd060b8` |
| [README.md](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/README.md) | `7d4f4b16a8fb990fbb96af83863b03be1056e3b7` |
| [pyproject.toml](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/pyproject.toml) | `a7b1c56eb69bf2c5ce46bf9a85cba4966c9205b1` |
| [claude_history_explorer/cli.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/cli.py) | `1d9e48bf17ac72546bd7291b9ea636f03400fcc9` |
| [claude_history_explorer/history.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/history.py) | `dfab980fe170914cdf42f8e00874b38eb068bd53` |
| [claude_history_explorer/models.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/models.py) | `57cb9396f5494a01a07cf30810ffd1d8126ac712` |
| [claude_history_explorer/parser.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/parser.py) | `cb0a6d4e0582c282755d46291ada239c358262d9` |
| [claude_history_explorer/projects.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/claude_history_explorer/projects.py) | `777e51b1740b581b810c65cef8c4035c9889a463` |
| [tests/conftest.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/conftest.py) | `6edf993e0d6053f791d854a1d9b9723248a183c7` |
| [tests/test_cli_integration.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_cli_integration.py) | `c1700972d9b6131f1cb4eb93baaae27c7d346bdf` |
| [tests/test_history.py](https://github.com/adewale/claude-history-explorer/blob/f663f6aabcc649b4b57d9d2fcc808d5508e7e4f5/tests/test_history.py) | `eefddc24a332fcd0408b4097ca68d618a752fea5` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [replay.log](../evidence/claude-history-explorer/replay.log) | `6dbc9c0a0abc528b098ebb724534d55cb96bcafe3d8ea299f19f64a6964ae0f2` |
| [replay.py](../evidence/claude-history-explorer/replay.py) | `36a7d7a5d67366da3dcb6e53615d9937a47e5858ef883e503db8ded96a17e580` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv, actions/setup-node - Update #1732120641](https://github.com/adewale/claude-history-explorer/actions/runs/45780670908) | dynamic | success |
| [github_actions in /. - Update #1732120509](https://github.com/adewale/claude-history-explorer/actions/runs/45780667827) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv, actions/setup-node - Update #1716072836](https://github.com/adewale/claude-history-explorer/actions/runs/44485114592) | dynamic | success |
| [github_actions in /. - Update #1716072728](https://github.com/adewale/claude-history-explorer/actions/runs/44485110986) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv, actions/setup-node - Update #1697880181](https://github.com/adewale/claude-history-explorer/actions/runs/43180537714) | dynamic | success |
| [github_actions in /. - Update #1697880000](https://github.com/adewale/claude-history-explorer/actions/runs/43180531672) | dynamic | success |
| [github_actions in /. - Update #1683219350](https://github.com/adewale/claude-history-explorer/actions/runs/42037354130) | dynamic | success |
| [github_actions in /. - Update #1683219329](https://github.com/adewale/claude-history-explorer/actions/runs/42037350298) | dynamic | success |
| [CI](https://github.com/adewale/claude-history-explorer/actions/runs/42037338474) | push | success |
| [Action pinning](https://github.com/adewale/claude-history-explorer/actions/runs/42037338680) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#10 Add GitHub Actions CI](https://github.com/adewale/claude-history-explorer/pull/10) | `tests/test_cli_integration.py` |
| [#3 Add test and branch coverage reporting](https://github.com/adewale/claude-history-explorer/pull/3) | `tests/test_cli_integration.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#18 Bump the github-actions group with 4 updates](https://github.com/adewale/claude-history-explorer/pull/18) | 1 |
