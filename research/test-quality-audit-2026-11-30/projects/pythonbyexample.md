# adewale/pythonbyexample

The host verifier caught an incorrect output in the Hello World lesson, but its diagnostic sent the contributor to the editable program on line 21. The failing walkthrough cell starts on line 25. The same offset error affected all 341 cell locations in the pinned catalog. Preserving line breaks while extracting the program corrected all 341 in a scratch copy.

Frozen default branch `main` at [`c4dd36369273`](https://github.com/adewale/pythonbyexample/tree/c4dd36369273a76a93bf09e8afe2034ae8df3f3d).

## Reviewed scope

The frozen tree has 386 blobs, 17 Python test modules and 110 authored Markdown lessons. The review covered the canonical loader, the host verifier, the frontmatter property, and the documented source-location contract. It independently counted cell openings in all 110 lessons and ran the native host verifier on one lesson with controlled edits. The corpus-wide count measures source positions. It does not constitute local execution of all 110 Worker programs.

**Host lesson verification** — Makefile:72 runs scripts/verify_examples.py after the build. Makefile:135 includes it in make verify on main pushes and pull requests. The focused native command was /usr/bin/python3.13 scripts/verify_examples.py hello-world.

Exact-SHA Verify run 43629623138, job 132553140599, succeeded on November 14. Its retained log records 110 verified examples on Python 3.13. This was also the latest main Verify run in the frozen branch sample. Locally the unmodified selected lesson passed.

**Python unittest and Hypothesis** — Makefile:20 runs Python unittest discovery. The local selection was tests/test_parser_properties.py, which exercises frontmatter separation and the first Markdown body line.

The same exact-SHA hosted job recorded 251 passing tests and named the frontmatter property. Local unittest discovery selected and passed that property on Python 3.13.5.

**Learner-facing Worker and browser** — .github/workflows/verify.yml:35 starts the local Worker. Makefile:51 and Makefile:56 select the browser layout and runtime example checks. The Worker check compares the rendered result of each submitted program as described in README.md:128.

The exact-SHA Verify job succeeded and its log reports 110 Worker examples. November 26 Dependabot checks on the same SHA were dependency updates. This audit did not start Pywrangler or Chromium.

## Findings and retained proof

### The verifier points to the editable program when a walkthrough cell fails

A contributor who follows an output-mismatch diagnostic should land on the opening line of the failing cell in the authored Markdown.

src/example_loader.py:91 removes the complete program, including its embedded newlines. src/example_loader.py:117 then counts through that shortened body and src/example_loader.py:199 uses the resulting line in the error that scripts/verify_examples.py:77 publishes. On the clean corpus, 341 of 341 parsed cell positions differed from their literal openers. For example, the first packages cell starts at src/example_sources/packages.md:57 and received line 22. With only Hello World's output fence changed to 'hello planet', the native verifier correctly exited 1 and printed expected 'hello planet', got 'hello world', but reported line 21. Adding a comment and a blank line before the cell moved the opener to 27 and left the report at 21. Preserving the extracted program's newline count in scratch produced 25 and 27 on those same failures and matched all 341 clean source positions. The property at tests/test_parser_properties.py:55 checks the earlier frontmatter boundary, and tests/test_app.py:523 checks a successful lesson.

Expected behavior comes from the explicit file-and-start-line requirement in docs/example-source-format-spec.md:521 and the physical :::cell opener in src/example_sources/hello-world.md:25. The counted marker is independent of the loader's offsets.

Repair the source position at the parser boundary and cover the emitted filename and cell-start line through the host verifier. Use the original Markdown opener as the expectation, including a fixture whose program length changes.

History comparison — related mechanism — November 23 PR #13 and the November 26 'Retained good tests' frontmatter property asserted the first body line after TOML. This defect occurs downstream when program extraction changes the body used for cell positions. The November 26 findings reviewed the Worker preview, focused slug selection and the disjoint-cell gate. The November 29 Reset finding concerned browser state.

Evidence classification — witnessed, product behavior.

[docs/example-source-format-spec.md L521](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/docs/example-source-format-spec.md#L521) [src/example_sources/hello-world.md L25](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources/hello-world.md#L25) [src/example_sources/packages.md L57](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources/packages.md#L57) [tests/test_parser_properties.py L55](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/tests/test_parser_properties.py#L55) [scripts/verify_examples.py L77](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/scripts/verify_examples.py#L77) [src/example_loader.py L91](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_loader.py#L91) [src/example_loader.py L117](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_loader.py#L117) [src/example_loader.py L199](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_loader.py#L199) [tests/test_app.py L523](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/tests/test_app.py#L523)

### Keep the authored per-cell output check

A walkthrough cell's stdout must match its own output fence. Equivalent Python spelling and comments may change without changing the answer.

src/example_loader.py:194 runs each supported cell in the shared namespace and src/example_loader.py:198 compares its stdout with the authored fence. The shipped Hello World passed. An incorrect fence failed with the actual and expected words. A comment, blank line and single-quoted literal passed with unchanged output, and the incorrect fence still failed after the scratch location repair.

Expected behavior comes from docs/example-source-format-spec.md:325 and the checked-in 'hello world' output in src/example_sources/hello-world.md:33.

Keep this executable check and its independent authored expectation. The frontmatter property remains useful for its separate metadata and body-start contract.

History comparison — no finding — November 23 PR #6 distinguished authored cell comparisons from generated whole-program output. November 26 explicitly retained verify_example_output and the frontmatter round-trip. These controls confirm the cell-output decision on the pinned revision.

Evidence classification — witnessed, positive control.

[docs/example-source-format-spec.md L325](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/docs/example-source-format-spec.md#L325) [src/example_sources/hello-world.md L33](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources/hello-world.md#L33) [src/example_loader.py L194](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_loader.py#L194) [src/example_loader.py L198](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_loader.py#L198)

## Executed checks

**Baseline** — Both commands exited 0. The verifier selected one lesson and the unittest selection ran one property. The replay restored all 111 catalog files from embedded data and checked each against its frozen Git blob.

```text
From the audit root: /usr/bin/python3.13 evidence/public/pythonbyexample/verify_cell_lines.py. In its isolated copy it runs /usr/bin/python3.13 scripts/verify_examples.py hello-world and /usr/bin/python3.13 -m unittest discover -s tests -p test_parser_properties.py -v.
```

**Control** — Exit 0. All 341 cells across 110 lessons had mismatching source lines. First-cell examples included Hello World (25 reported as 21), Packages (57 as 22), and Files and Pathlib (63 as 23). The census did not inject an error into those lessons.

```text
In verify_cell_lines.py, run the clean catalog location census with /usr/bin/python3.13 -c inspect_offsets. It calls the target load_examples() and pairs each parsed cell with the corresponding literal opener in its file.
```

**Fault** — Embed exited 0. The checker exited 1 with the intended expected/actual mismatch. It reported line 21 (a print call), four lines before the failing cell.

```text
In the same replay, replace only the hello-world.md authored output fence 'hello world' with 'hello planet', run /usr/bin/python3.13 scripts/embed_example_sources.py, then /usr/bin/python3.13 scripts/verify_examples.py hello-world.
```

**Allowed** — Correct output exited 0. Changing the fence to 'hello planet' after that allowed edit exited 1, still at line 21 (now the comment). The source opener had moved to 27.

```text
In the replay's longer-program fixture, insert a program comment and blank line, use single quotes for the same string, regenerate with scripts/embed_example_sources.py and rerun /usr/bin/python3.13 scripts/verify_examples.py hello-world.
```

**Control** — The same malformed fixtures exited 1 and reported their actual lines 27 and 25. The restored original lesson and the property exited 0. The repeated location census found 0 mismatches across the same 341 cells. The complete replay exited 0.

```text
Run the scratch repair cases in evidence/public/pythonbyexample/verify_cell_lines.py. Preserve original newline count during program extraction, then run the same verifier, frontmatter property and clean catalog census.
```

## Invariant owner and independent checks

The canonical Markdown loader creates Cell.line at src/example_loader.py:117 and passes it to catalog consumers at src/example_loader.py:164. Preserving the original source offsets there lets every consumer report the same location. The verifier still needs an independent physical-marker expectation for its published diagnostic and the separate authored stdout fence for its behavior check.

## Proposed pull requests

### Create · Preserve Markdown source lines in walkthrough cell diagnostics

Repair offset preservation in the example loader. A normal verifier invocation should reject incorrect output at the physical :::cell line, track a changed program length, and continue accepting equivalent edits and accurate output.

All eight frozen heads and changed-path lists were verified and complete. PR #23 covers request limits and Turnstile in tests/test_app.py, tests/test_main_observability.py and tests/test_worker_asgi_bridge_scope.py. PR #51 changes only the Hypothesis lock. PR #50 updates setup-uv in the workflow. PRs #45–49 change npm manifests and locks. None owns Markdown source positions.

## Limits

- The 341-cell census inspected production-loader metadata against the checked-in Markdown. Native error diagnostics were exercised on one lesson in two layouts.
- The local run selected one Python test module and one host-verifier lesson. The full unittest, hosted Worker and browser results come from exact-SHA CI. Other source-field diagnostics and instructional prose quality were outside the sample.

## Tooling observation

Here the same public command returned the correct exit code, expected text and actual text while citing the wrong source location. An independent check of the physical marker exposed the error without evaluating lesson prose.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/verify.yml](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/.github/workflows/verify.yml) | `d506dd11271c80d9154cdfcb19d55727ce67a9f9` |
| [CONTRIBUTING.md](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/CONTRIBUTING.md) | `1eceaf7443bc43cd5f3144321c787dd787c6fa94` |
| [Makefile](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/Makefile) | `6409ebeba7ed308562ebffa1caa381523befa9df` |
| [README.md](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/README.md) | `87937d4971c282b5b9ffaef4524c49ce243d33f2` |
| [docs/example-source-format-spec.md](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/docs/example-source-format-spec.md) | `712b00f54f5bb52703ebbc751ba07e35231a917d` |
| [pyproject.toml](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/pyproject.toml) | `e7db556498e9edc887ab19d736809820c86cf7e4` |
| [scripts/_common.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/scripts/_common.py) | `ee99da385c4690cbe0974e4bd3ea56c20ca531f5` |
| [scripts/check_program_covers_cells.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/scripts/check_program_covers_cells.py) | `07711c2cb49afdb0226275419bcca06b7d69f006` |
| [scripts/check_runtime_examples.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/scripts/check_runtime_examples.py) | `fd26e3be1add5e910128f913f040744582a5a46a` |
| [scripts/embed_example_sources.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/scripts/embed_example_sources.py) | `51672dfbb544058a765ce9cd4ad358d4f100f93b` |
| [scripts/verify_examples.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/scripts/verify_examples.py) | `73a65b89ffca217156c82e78e919525fdbe34bc6` |
| [src/example_loader.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_loader.py) | `15c2d06f362f0a18bbfc1c8776eb6acbceb8d636` |
| [src/example_sources/files-and-pathlib.md](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources/files-and-pathlib.md) | `a862e00fe33d7eb99a3385e9b240597646b34891` |
| [src/example_sources/hello-world.md](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources/hello-world.md) | `f832a40fb803c844693908732216499f0d626437` |
| [src/example_sources/manifest.toml](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources/manifest.toml) | `c33abc61120634023cd01ebf1a4f10bfb284e30d` |
| [src/example_sources/packages.md](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources/packages.md) | `eac739b654b22270d12e2e96725ce2249f553b08` |
| [src/example_sources_data.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/example_sources_data.py) | `48e55c2f218906e6ab92eabfc1044113f6b7bf95` |
| [src/examples.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/examples.py) | `1c3dee8bf5467ac4d8b7bdc032239f83c78418b0` |
| [src/templates/example.html](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/src/templates/example.html) | `3c224e9eb47b499bee3a8de264795966fa0d434a` |
| [tests/test_app.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/tests/test_app.py) | `e7f7fe226ce13b42e00c873699b50a23a6660143` |
| [tests/test_example_content.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/tests/test_example_content.py) | `c2bb040a47708f976d6c53f3787821f6d4a5e0a0` |
| [tests/test_markdown_migration_prereqs.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/tests/test_markdown_migration_prereqs.py) | `f76180436ad031fbf80d50ad8be7adbe24a871e2` |
| [tests/test_parser_properties.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/tests/test_parser_properties.py) | `b6ca5ee8967494b56031b68715161afaca6da406` |
| [tests/test_quality_checks.py](https://github.com/adewale/pythonbyexample/blob/c4dd36369273a76a93bf09e8afe2034ae8df3f3d/tests/test_quality_checks.py) | `c8cb12d508dd57ba108ff96175514c94303c1052` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [verify_cell_lines.log](../evidence/pythonbyexample/verify_cell_lines.log) | `728c957a4932c461af19bbdbb1bb0826b7491aab8f9543982340ffda4609a743` |
| [verify_cell_lines.py](../evidence/pythonbyexample/verify_cell_lines.py) | `1561bc690999aca07364eedcf68080bb5330f44bda5f5894a5957ac011b5a84c` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in /. - Update #1731422286](https://github.com/adewale/pythonbyexample/actions/runs/45728430222) | dynamic | success |
| [uv in /. - Update #1731422277](https://github.com/adewale/pythonbyexample/actions/runs/45728430316) | dynamic | success |
| [uv in /. - Update #1715431594](https://github.com/adewale/pythonbyexample/actions/runs/44428650735) | dynamic | success |
| [github_actions in /. - Update #1715431597](https://github.com/adewale/pythonbyexample/actions/runs/44428650792) | dynamic | success |
| [npm_and_yarn in /. - Update #1715431590](https://github.com/adewale/pythonbyexample/actions/runs/44428650736) | dynamic | success |
| [Action pinning](https://github.com/adewale/pythonbyexample/actions/runs/43629623085) | push | success |
| [Verify](https://github.com/adewale/pythonbyexample/actions/runs/43629623138) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#6 Audit remediation: Worker security, content, and release gates](https://github.com/adewale/pythonbyexample/pull/6) | `src/example_loader.py`, `tests/test_app.py` |
| [#9 Harden runner security, accessibility, and release checks](https://github.com/adewale/pythonbyexample/pull/9) | `tests/test_app.py` |
| [#13 Property-test Markdown frontmatter parsing](https://github.com/adewale/pythonbyexample/pull/13) | `tests/test_parser_properties.py` |
| [#15 Lock production Python packages and refresh dependencies](https://github.com/adewale/pythonbyexample/pull/15) | `tests/test_app.py` |
| [#19 Draw figures from their cells, paint them with theme tokens, and check figure content](https://github.com/adewale/pythonbyexample/pull/19) | `tests/test_app.py` |
| [#20 Measure rendered styles in the browser, smoke-test deploys, warn before waivers expire](https://github.com/adewale/pythonbyexample/pull/20) | `tests/test_app.py` |
| [#23 Verify request limits and Turnstile behavior through runtime boundaries](https://github.com/adewale/pythonbyexample/pull/23) | `tests/test_app.py` |
| [#28 Replace figure CSS-text tests with rendered color contracts](https://github.com/adewale/pythonbyexample/pull/28) | `tests/test_app.py` |
| [#44 Show the prose readers were missing, fix the run loop, and stop loading third-party scripts](https://github.com/adewale/pythonbyexample/pull/44) | `src/example_loader.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#51 Bump hypothesis from 6.170.15 to 6.170.17](https://github.com/adewale/pythonbyexample/pull/51) | 1 |
| [#50 Bump astral-sh/setup-uv from 10.3.3 to 10.4.0 in the github-actions group](https://github.com/adewale/pythonbyexample/pull/50) | 1 |
| [#49 Bump shiki from 4.4.3 to 4.6.0](https://github.com/adewale/pythonbyexample/pull/49) | 2 |
| [#48 Bump @codemirror/language from 6.12.4 to 6.13.1](https://github.com/adewale/pythonbyexample/pull/48) | 2 |
| [#47 Bump wrangler from 4.158.0 to 4.162.0](https://github.com/adewale/pythonbyexample/pull/47) | 2 |
| [#46 Bump esbuild from 0.25.12 to 0.28.2](https://github.com/adewale/pythonbyexample/pull/46) | 2 |
| [#45 Bump @codemirror/view from 6.43.13 to 6.43.15](https://github.com/adewale/pythonbyexample/pull/45) | 2 |
| [#23 Verify request limits and Turnstile behavior through runtime boundaries](https://github.com/adewale/pythonbyexample/pull/23) | 3 |
