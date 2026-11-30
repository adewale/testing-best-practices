# adewale/skill_scanner

The pinned --list-paths command correctly identified existing and absent directories. Five nearby tests still passed when an isolated change labelled an absent directory as present. A separate README comparison correctly rejected a wrong documented path. Add one CLI status test and retain the documentation comparison.

Frozen default branch `main` at [`eb71f89d32b3`](https://github.com/adewale/skill_scanner/tree/eb71f89d32b385e8e3d1e251af2c17dce5968aa3).

## Reviewed scope

The complete frozen tree has 21 blobs and five test modules. The sample covers the documented --list-paths operation, two infrastructure tests of the default paths, one parser-help test, and two README comparisons. Runtime controls use two ordinary local directory names and the real script entry point. The detection, property, remote URL, self-scan and lint tiers were outside local execution.

**Infrastructure and documentation pytest checks** — pyproject.toml:29 selects test_*.py. The test job for eligible pushes and pull requests runs python -m pytest -v --tb=short --cov --cov-branch --cov-report=term-missing on Python 3.11, 3.12 and 3.13 (.github/workflows/ci.yml:3, .github/workflows/ci.yml:14, .github/workflows/ci.yml:32). The local run selected TestGetDefaultSkillPaths, TestCLIParser, TestReadmeDefaultPaths and TestReadmeCLIFlags.

Exact frozen main SHA and latest main CI run 42037871601 on November 5, 2026. The test jobs for 3.11 (127280624917), 3.12 (127280624939) and 3.13 (127280624303) all succeeded. Later main runs in the captured history were dependency updates. Five selected tests passed locally with Python 3.12.14 and pytest 9.1.1.

**User-facing local directory listing** — README.md:35 documents --list-paths. The evidence replay executes skill_scanner.py with that argument via runpy, a temporary project and a substituted Path.home(). Startup, argument parsing, directory existence and stdout use the checked-out implementation.

Audit replay on the pinned source returned normally and marked project/skills present and project/.skills absent. The explicit fixture invocations in .github/workflows/ci.yml:41 exercise a different CLI mode.

## Findings and retained proof

### The selected tests accept an incorrect directory-existence marker

--list-paths tells users which default directories currently exist. Each status must correspond to its own path.

test_infrastructure.py:389 checks list element types, test_infrastructure.py:394 checks the count, and test_infrastructure.py:722 calls --help. test_documentation.py:89 and test_documentation.py:110 compare paths and option names. None of these five selected cases runs the --list-paths branch at skill_scanner.py:3400. Removing the call parentheses from p.exists() at skill_scanner.py:3403 made the absent project/.skills print [Y]. All five still passed, while the independent listing check exited 1. The pinned source and reversed row order both passed the same check.

Expected behavior comes from README.md:35 promises the existence indication. README.md:62 and README.md:63 list project/skills and project/.skills. The replay creates only project/skills on disk.

Add one real CLI listing case with an existing and an absent documented directory. Associate each status with its path and allow row reordering. Keep the two existing README comparisons.

History comparison — related mechanism. The November 23 catalogue records PR #13 incorporating the README path/flag checks from closed PR #14. The November 26 retained-good-tests section identifies test_documentation.py:71 and :96, and finding skill_scanner-03 concerned a copied JSON publisher. The November 29 sections on counting a local skill twice and reporting a missing explicit directory concern scan results. This witness concerns the existence label in the separate discovery-only command.

Evidence classification — witnessed, missed fault.

[test_infrastructure.py L389](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_infrastructure.py#L389) [test_infrastructure.py L394](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_infrastructure.py#L394) [test_infrastructure.py L722](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_infrastructure.py#L722) [test_documentation.py L89](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_documentation.py#L89) [test_documentation.py L110](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_documentation.py#L110) [skill_scanner.py L3400](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/skill_scanner.py#L3400) [skill_scanner.py L3403](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/skill_scanner.py#L3403) [README.md L35](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/README.md#L35) [README.md L62](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/README.md#L62) [README.md L63](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/README.md#L63)

### Keep the README default-location comparison

The documented default-location table agrees with the default paths returned for distinct account and project directories.

test_documentation.py:71 normalizes the real paths to README syntax, then compares both sets at test_documentation.py:89. Changing only the README entry ./skills/ to ./retired-skills/ failed exactly this assertion with both differing entries in the message. Four other selected tests passed, and the listing still reported both fixture states correctly.

Expected behavior comes from README.md:54 lists default locations. skill_scanner.py:656 defines the live path supplier used by the CLI at skill_scanner.py:3402.

Retain this independent documentation check. It detects a stale documented location even when the executable still lists the right paths and statuses.

History comparison — known replay of a retained check. PR #13 incorporated PR #14’s comparison against the live path supplier. The November 26 retained-good-tests section cites test_documentation.py:71 and :96. The independent November 30 control changed one README entry.

Evidence classification — witnessed, positive control.

[test_documentation.py L89](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_documentation.py#L89) [test_documentation.py L71](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_documentation.py#L71) [skill_scanner.py L656](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/skill_scanner.py#L656) [skill_scanner.py L3402](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/skill_scanner.py#L3402) [README.md L54](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/README.md#L54)

## Executed checks

**Baseline** — Exit 0. Five native tests passed. The script returned normally with skills [Y] and .skills [N]. The independent listing check exited 0.

```text
From /workspace/test-quality-audit-2026-11-30, PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=/tmp/skill-scanner-audit-6OBhaPjW/hookdeps /tmp/test-audit-validation/bin/python -B evidence/public/skill_scanner/replay.py sources/skill_scanner baseline
```

**Fault** — Exit 1 from the independent listing check. The five native tests passed and the CLI returned normally. A missing invocation of p.exists() changed the absent .skills row from [N] to [Y] in a scratch copy.

```text
From /workspace/test-quality-audit-2026-11-30, PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=/tmp/skill-scanner-audit-6OBhaPjW/hookdeps /tmp/test-audit-validation/bin/python -B evidence/public/skill_scanner/replay.py sources/skill_scanner fault
```

**Allowed** — Exit 0. Reversing the order in which the CLI prints paths preserved both status associations. The five native tests and the listing check passed.

```text
From /workspace/test-quality-audit-2026-11-30, PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=/tmp/skill-scanner-audit-6OBhaPjW/hookdeps /tmp/test-audit-validation/bin/python -B evidence/public/skill_scanner/replay.py sources/skill_scanner allowed
```

**Control** — Exit 1 from native pytest. The wrong README path caused precisely TestReadmeDefaultPaths.test_table_matches_scanned_paths to fail, reporting extra ./retired-skills/ and missing ./skills/. Four other tests and the independent listing check passed.

```text
From /workspace/test-quality-audit-2026-11-30, PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=/tmp/skill-scanner-audit-6OBhaPjW/hookdeps /tmp/test-audit-validation/bin/python -B evidence/public/skill_scanner/replay.py sources/skill_scanner docs-control
```

## Invariant owner and independent checks

get_default_skill_paths() constructs candidate locations from the account, project and XDG roots at skill_scanner.py:672. The CLI queries real filesystem state at display time at skill_scanner.py:3403. Directory existence can change after list construction. One output-boundary check and the independent README membership check cover different facts without adding a stored status or type.

## Proposed pull requests

### Create · Test --list-paths status for present and absent directories

The CLI parser and publisher own this behavior. Use a temporary account and project, create one of the two documented project directories and execute main() with --list-paths. Verify each directory’s status by path. The omitted p.exists() call must fail the test, and reversed display order must pass.

Frozen open PR scopes were verified at their listed heads with complete file lists. #9 touches skill_scanner.py and test_infrastructure.py for remote directory scans and symlink handling. #5 changes Markdown image analysis. #16 updates CI action versions. Their descriptions and changed paths identify no repair to the local --list-paths existence display.

## Limits

- The independent CLI probe ran the real script through runpy in Python 3.12 with account discovery redirected to a temporary directory. It exercised two real paths. The full suite, the other Python versions locally, and scanning/detection behavior were outside this sample.

## Tooling observation

A documentation check could reject a stale path yet accept an incorrect status on that same path. Pairing one present/absent filesystem fixture with a separate documentation-only fault distinguishes these two test owners.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/.github/workflows/ci.yml) | `c6db9c19676dbb51d9ab8bed75d59181cb32a052` |
| [README.md](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/README.md) | `5116ea0fcde29155071bd29ec9c6fd5177afb2b5` |
| [TESTING.md](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/TESTING.md) | `f2453bd5fc326ec687f15804a8a1370c984a2714` |
| [conftest.py](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/conftest.py) | `c3056546931c58b83ea042a849fec44fa8e78280` |
| [fixtures/skills/benign/SKILL.md](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/fixtures/skills/benign/SKILL.md) | `482ce3901569610e7f07e383be68350b3d38b94b` |
| [pyproject.toml](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/pyproject.toml) | `c73e37b4404706358bde3136b6c55e2f5802931f` |
| [skill_scanner.py](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/skill_scanner.py) | `d6cafc44c8110a2c9d63fbf69b18f3c8cbd4e048` |
| [test_documentation.py](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_documentation.py) | `4172f75bcd260208b7931f3685afa2062e21caca` |
| [test_infrastructure.py](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_infrastructure.py) | `a9c69b2a8bb4781cc6260e825f5b79de903de387` |
| [test_scanning.py](https://github.com/adewale/skill_scanner/blob/eb71f89d32b385e8e3d1e251af2c17dce5968aa3/test_scanning.py) | `f72575b1057322c3ee1687681d300277d878b685` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [allowed.log](../evidence/skill_scanner/allowed.log) | `ca2870e030cdc442d50e0c3a9d08785c6968fd5948800f5a27bf3d80d50d5f9c` |
| [baseline.log](../evidence/skill_scanner/baseline.log) | `8a06feca705c6bcb1f7ffe43c29e88696608f02181be0ca041726e02a056a261` |
| [docs-control.log](../evidence/skill_scanner/docs-control.log) | `63b2ae2adb78bff3eb5fe8bd17529a8aaa08d19f546247c5c561c19e28ecb7bf` |
| [fault.log](../evidence/skill_scanner/fault.log) | `3f936925784ce54c7a3065b72b4ea10ed206754e84b3638177324de513f2acb8` |
| [replay.py](../evidence/skill_scanner/replay.py) | `8ee9480b44efd4ac09826b84b97ca39d293f83d10507e50b562d2c3ea3c2f238` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python - Update #1731939203](https://github.com/adewale/skill_scanner/actions/runs/45766806912) | dynamic | success |
| [github_actions in /. - Update #1731939104](https://github.com/adewale/skill_scanner/actions/runs/45766802986) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python - Update #1715917127](https://github.com/adewale/skill_scanner/actions/runs/44470675494) | dynamic | success |
| [github_actions in /. - Update #1715917019](https://github.com/adewale/skill_scanner/actions/runs/44470670580) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python - Update #1697710591](https://github.com/adewale/skill_scanner/actions/runs/43167002434) | dynamic | success |
| [github_actions in /. - Update #1697708651](https://github.com/adewale/skill_scanner/actions/runs/43166929606) | dynamic | success |
| [github_actions in /. - Update #1683222936](https://github.com/adewale/skill_scanner/actions/runs/42037890215) | dynamic | success |
| [github_actions in /. - Update #1683222864](https://github.com/adewale/skill_scanner/actions/runs/42037886190) | dynamic | success |
| [Action pinning](https://github.com/adewale/skill_scanner/actions/runs/42037871188) | push | success |
| [CI](https://github.com/adewale/skill_scanner/actions/runs/42037871601) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Add comprehensive test suite with 174 tests across three tiers](https://github.com/adewale/skill_scanner/pull/2) | `test_documentation.py`, `test_infrastructure.py` |
| [#4 Add TESTING.md and code quality tools](https://github.com/adewale/skill_scanner/pull/4) | `test_documentation.py`, `test_infrastructure.py` |
| [#13 Test audit: real CI self-scan gate and coverage floor; two-sided tests for every regex rule; fix 4 rule bugs and doc drift](https://github.com/adewale/skill_scanner/pull/13) | `test_documentation.py` |
| [#14 Test audit: test every regex rule from both sides; fix 4 rule bugs and doc drift](https://github.com/adewale/skill_scanner/pull/14) | `skill_scanner.py`, `test_documentation.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#16 Bump the github-actions group with 2 updates](https://github.com/adewale/skill_scanner/pull/16) | 1 |
| [#9 Add directory-level scanning and symlink detection for skills](https://github.com/adewale/skill_scanner/pull/9) | 4 |
| [#5 Detect prompt injection hidden in markdown image alt-text](https://github.com/adewale/skill_scanner/pull/5) | 3 |
