# adewale/python-workers-skill

The documented syntax check catches a missing colon in the published Quick Start. Moving that example inside a Markdown blockquote makes the same error pass CI's checker. An independent GitHub-Flavored Markdown parser found 202 code blocks in the frozen guides and none inside blockquotes. The finding concerns future edits to the guides. One repair belongs in the existing code-block checker.

Frozen default branch `main` at [`4248d3ca8de1`](https://github.com/adewale/python-workers-skill/tree/4248d3ca8de186b010b8638264bd0b6aa4a08aa6).

## Reviewed scope

The frozen tree has 28 files, including nine Markdown documents, four checker scripts, three workflows, four prose eval cases and one local Worker probe. The sample covers discovery and compilation of the Quick Start across all nine documents and a baseline check of the installable directory. The repository owns the skill, its examples and its checks. Cloudflare's runtime, the Python SDK, the linked example projects and model performance are outside the tested behavior.

**Published Markdown, package boundary and verification date** — .github/workflows/install-boundary.yml:16 checks out full history. On pull requests and main pushes, its Python 3.12 job runs scripts/check_install_boundary.py, scripts/check_code_blocks.py and scripts/check_last_verified.py in order at .github/workflows/install-boundary.yml:25.

The exact-SHA install-boundary job succeeded on November 5, run 42037788638, job 127280351506. Locally the package and syntax checks ran with Python 3.12.14. The temporary Git indexes contained every tracked Markdown file. The history-dependent freshness command was outside the local run.

**Manual workerd probe and skill evals** — README.md:79 documents python3 scripts/check_runtime_claims.py as manual. scripts/check_runtime_claims.py:37 records 12 expected observations. tests/runtime/src/entry.py:33 runs a real query, and tests/runtime/wrangler.jsonc:6 sets compatibility_date 2025-12-01. tests/evals.json:5 begins four prose prompts.

The probe records Wrangler 4.147.0 and workers-runtime-sdk 1.9.2 as its reference. tests/runtime/uv.lock:239 pins workers-py 1.17.6 and tests/runtime/uv.lock:258 pins the SDK. The manual command can fetch Wrangler. No fresh runtime or model result was collected.

**Static checks** — .github/workflows/ruff.yml:21 runs uvx ruff@0.16.0 check . on pull requests and main pushes. .github/workflows/action-pinning.yml:33 runs the separate workflow-pin check.

Exact-SHA lint job 127280350757 and Check action pins job 127280351048 succeeded November 5. These jobs were outside the local Markdown trials.

## Findings and retained proof

### The syntax check overlooks a Python fence inside a Markdown blockquote

A published, Python-tagged example must compile when a contributor presents it as a blockquote. The same typo must produce a diagnostic in both presentations.

scripts/check_code_blocks.py:37 matches a fence after whitespace. At scripts/check_code_blocks.py:62 the scanner skips an unmatched line. In the tracked Quick Start copy, deleting the colon at skills/python-workers/references/python-workers/README.md:38 failed at that line when unquoted (exit 1). Wrapping the same example in a blockquote reduced the native count from 139 Python blocks to 138. Both quoted versions exited 0, although the independent compiler reported expected ':' for the broken one. The native checker saw 164 parseable blocks in both quoted cases.

Expected behavior comes from README.md:76 promises to compile every Python block in tracked Markdown. The Quick Start at skills/python-workers/references/python-workers/README.md:33 supplies the example. Pandoc 3.1.11.1 in GFM mode independently identified the quoted block and CPython 3.12.14 compiled its extracted contents.

Repair discovery in the existing checker. Count and compile the quoted example with the correct source location. Preserve the ordinary compiler, fragment handling and skipped-language reporting.

History comparison — related mechanism. Merged PR #10 added this tracked-Markdown parser and fixed ordinary malformed and mixed-language fences. The November 26 retained_good_tests entry for scripts/check_code_blocks.py:117 calibrated a malformed top-level example. November 26 python-workers-skill-02 and -03 and the November 29 published queue example concerned runtime errors in already-discovered code. The reviewed cases did not exercise a GitHub-Flavored Markdown blockquote.

Evidence classification — witnessed, gate selection, missed fault.

[skills/python-workers/references/python-workers/README.md L33](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/README.md#L33) [skills/python-workers/references/python-workers/README.md L38](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/README.md#L38) [scripts/check_code_blocks.py L37](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_code_blocks.py#L37) [scripts/check_code_blocks.py L62](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_code_blocks.py#L62) [README.md L76](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/README.md#L76)

### Keep Python 3.12 compilation and its source-line diagnostic

Valid top-level Python samples compile, and a syntax error in a discovered sample fails at its Markdown source line.

scripts/check_code_blocks.py:119 uses compile and scripts/check_code_blocks.py:154 maps SyntaxError to the file line. The original corpus passed with 165 parsed blocks, including 11 Python body fragments. The isolated missing-colon control failed at README.md line 38 with expected ':'. On the original nine files Pandoc independently counted 202 code blocks, including 139 tagged Python, matching the native inventory.

Expected behavior comes from README.md:76 specifies the runtime's Python minor version. .github/workflows/install-boundary.yml:24 selects 3.12. The Python grammar requires a colon after the async method signature at skills/python-workers/references/python-workers/README.md:38.

Keep this compiler and source-line check as the owner of Python syntax. Keep the independent package-boundary and manual runtime checks for what people install and what workerd actually does.

History comparison — no finding. Merged PR #10 established compilation on Python 3.12. November 26 retained_good_tests preserved the named compiler and its malformed top-level control. November 29's published queue example demonstrated the separate runtime contract.

Evidence classification — witnessed, positive control.

[skills/python-workers/references/python-workers/README.md L38](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/README.md#L38) [.github/workflows/install-boundary.yml L24](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/.github/workflows/install-boundary.yml#L24) [scripts/check_code_blocks.py L119](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_code_blocks.py#L119) [scripts/check_code_blocks.py L154](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_code_blocks.py#L154) [README.md L76](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/README.md#L76)

## Executed checks

**Baseline** — Syntax exit 0, 202 fences in nine files, 165 parsed including 139 Python. Independent GFM parse counted 202 total and 139 Python with zero quoted blocks. Install boundary exit 0 for skills/python-workers.

```text
From the audit root, python3 evidence/public/python-workers-skill/replay.py runs all four cases. In baseline, python3 scripts/check_code_blocks.py and python3 scripts/check_install_boundary.py run on frozen inputs in a temporary Git index.
```

**Control** — Exit 1. The diagnostic named skills/python-workers/references/python-workers/README.md:38 and reported expected ':'. CPython independently rejected the rendered block at snippet line 5.

```text
The unquoted-fault case of evidence/public/python-workers-skill/replay.py runs python3 scripts/check_code_blocks.py after dropping the async def colon at Quick Start line 38.
```

**Allowed** — Pandoc found the Python CodeBlock inside a BlockQuote and CPython compiled it. The native command exited 0 and counted 138 Python blocks, one fewer than baseline.

```text
The quoted-allowed case of evidence/public/python-workers-skill/replay.py runs pandoc --from=gfm --to=json on the Quick Start and python3 scripts/check_code_blocks.py after quoting its valid example.
```

**Fault** — Pandoc exit 0, one quoted Quick Start CodeBlock. CPython reported expected ':' at snippet line 5. The native checker exited 0 with 164 parsed blocks and omitted the example.

```text
The quoted-fault case of evidence/public/python-workers-skill/replay.py runs the same Markdown parser and native checker with the identical missing colon inside the blockquote.
```

## Invariant owner and independent checks

Contributors author examples in editable Markdown. scripts/check_code_blocks.py:57 constructs the Block records used for both compilation and totals at scripts/check_code_blocks.py:163. Constructing those records from the Markdown structure and retaining original line numbers gives the checker one place to decide enrollment. The parser still needs input that exercises each supported presentation. Keep separate proof of package contents at scripts/check_install_boundary.py:85 and actual runtime values at scripts/check_runtime_claims.py:108.

## Proposed pull requests

### Create · Compile quoted Markdown examples and preserve their source lines

Change scripts/check_code_blocks.py and add focused controls to its existing route. Moving the healthy Quick Start into a blockquote should preserve its Python enrollment and pass. Removing the identical colon should then fail at Markdown line 38 in either presentation. Keep the existing ordinary syntax and fragment checks.

Both open heads and complete file lists were verified in the frozen PR data. #12 changes Ruff workflow triggers at .github/workflows/ruff.yml. #15 updates action versions in the install-boundary and Ruff workflows. Neither changes Markdown extraction. Merged #10 is the historical owner.

## Limits

- The four cases cover one Quick Start block and one Markdown container. The baseline inventory comparison covers all nine ordinary files. Other nested forms and runtime execution of the examples were outside the sample.
- Full repository history was absent from the local source snapshots. The manual workerd probe needs additional runtime tooling and can download Wrangler. The audit used the exact-SHA CI receipt for freshness and collected no new model, provider or SDK observations.

## Tooling observation

Capture the number of examples that reach compilation when reviewing a formatting-only change. Both quoted cases returned success. The change from 139 to 138 Python examples and an independent Markdown parse exposed the missing coverage.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.claude-plugin/marketplace.json](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/.claude-plugin/marketplace.json) | `ac9080dc545dbd91dcafa1d7556dcd1e5232ab8e` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [.github/workflows/install-boundary.yml](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/.github/workflows/install-boundary.yml) | `1e835663b43821e81e4719250a92bc34df474ac5` |
| [.github/workflows/ruff.yml](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/.github/workflows/ruff.yml) | `0528404cdd082c0e8608d6c761e52b51e941cd64` |
| [BEST_PRACTICES.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/BEST_PRACTICES.md) | `b24cf71180354d20891e4de66fc4d5e0a73ae9b9` |
| [README.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/README.md) | `8c433d50e8bd694be76552946dc008649fa2d4f3` |
| [SKILL_BEST_PRACTICES.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/SKILL_BEST_PRACTICES.md) | `9b2b860ffb871614e6594bc622f4b1757d67eb7c` |
| [package.json](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/package.json) | `ec259d27918bb32c0f0acc101b7e81b957243ad1` |
| [ruff.toml](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/ruff.toml) | `3ab0cc7593b3abf4523dc7004e30b1be11fc6f05` |
| [scripts/check_code_blocks.py](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_code_blocks.py) | `6af722a0d6a1491405b3c210627a1f155d0fef90` |
| [scripts/check_install_boundary.py](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_install_boundary.py) | `901e676db0b45e53355a664b6e50999ab6309ee2` |
| [scripts/check_last_verified.py](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_last_verified.py) | `7faadbbd9d1ee8ef5f2c26d54c836d6d0af52de2` |
| [scripts/check_runtime_claims.py](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/scripts/check_runtime_claims.py) | `b1ed7162b0115f220170561eac2b76b3b8640bf2` |
| [skills/python-workers/SKILL.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/SKILL.md) | `65a9ac84a69075c0b59e1c3aefb8494acb62b055` |
| [skills/python-workers/references/python-workers/README.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/README.md) | `8a9df5dec3a41233309db0ee49776e02e027f8a3` |
| [skills/python-workers/references/python-workers/api.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/api.md) | `ff96bf9a27760bd14f4fa67dfe0ca42a5e4266db` |
| [skills/python-workers/references/python-workers/configuration.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/configuration.md) | `cd89b7d1c3fff7fe1315b3c1734c8dad7a6ca826` |
| [skills/python-workers/references/python-workers/gotchas.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/gotchas.md) | `4507330aac20faf28f9f81a92e22318fa1f0d329` |
| [skills/python-workers/references/python-workers/patterns.md](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/skills/python-workers/references/python-workers/patterns.md) | `2125e89b38862fa78a368d3c7c9913d7e3fd5214` |
| [tests/evals.json](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/tests/evals.json) | `d3d00fc5e4fe8e7596e7bf7a842cb3dbc3451fe5` |
| [tests/runtime/pyproject.toml](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/tests/runtime/pyproject.toml) | `a0bc2135f74756c7c765d2133fae45d861c1bb93` |
| [tests/runtime/src/entry.py](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/tests/runtime/src/entry.py) | `e1f0a054f9815f66fa941f476317ad985405177c` |
| [tests/runtime/uv.lock](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/tests/runtime/uv.lock) | `2c7035049176a433a69ec2cc6d3aa771ed9c4280` |
| [tests/runtime/wrangler.jsonc](https://github.com/adewale/python-workers-skill/blob/4248d3ca8de186b010b8638264bd0b6aa4a08aa6/tests/runtime/wrangler.jsonc) | `7722d6d1cbd95028f20c9f87a94c74276010b798` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [fences.txt](../evidence/python-workers-skill/fences.txt) | `8e0300a8553099c49988de749482ca783592646419120bf9828fec7b98173e40` |
| [replay.py](../evidence/python-workers-skill/replay.py) | `dccd682661d309b83d6006d5d109ea2d612602b537de48e61ac736b0b3505ccb` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1733422704](https://github.com/adewale/python-workers-skill/actions/runs/45899066507) | dynamic | success |
| [github_actions in /. - Update #1733422613](https://github.com/adewale/python-workers-skill/actions/runs/45899063485) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1717291434](https://github.com/adewale/python-workers-skill/actions/runs/44620132311) | dynamic | success |
| [github_actions in /. - Update #1717291334](https://github.com/adewale/python-workers-skill/actions/runs/44620123804) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1699269597](https://github.com/adewale/python-workers-skill/actions/runs/43311660390) | dynamic | success |
| [github_actions in /. - Update #1699269491](https://github.com/adewale/python-workers-skill/actions/runs/43311655092) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1683993834](https://github.com/adewale/python-workers-skill/actions/runs/42113928110) | dynamic | success |
| [github_actions in /. - Update #1683993794](https://github.com/adewale/python-workers-skill/actions/runs/42113920465) | dynamic | success |
| [github_actions in /. - Update #1683222253](https://github.com/adewale/python-workers-skill/actions/runs/42037802904) | dynamic | success |
| [github_actions in /. - Update #1683222233](https://github.com/adewale/python-workers-skill/actions/runs/42037801354) | dynamic | success |
| [install-boundary](https://github.com/adewale/python-workers-skill/actions/runs/42037788638) | push | success |
| [Ruff](https://github.com/adewale/python-workers-skill/actions/runs/42037788641) | push | success |
| [Action pinning](https://github.com/adewale/python-workers-skill/actions/runs/42037788696) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#10 Check skill examples: parse every code block and enforce last_verified in CI; check runtime claims in workerd by hand](https://github.com/adewale/python-workers-skill/pull/10) | `scripts/check_code_blocks.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#15 Bump the github-actions group with 3 updates](https://github.com/adewale/python-workers-skill/pull/15) | 2 |
| [#12 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/python-workers-skill/pull/12) | 1 |
