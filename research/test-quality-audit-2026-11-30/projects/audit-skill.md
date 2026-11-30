# adewale/audit-skill

All 11 native oracle tests passed. One shared benchmark assertion gave full detection credit to a report denying that the README and SVG edits were out of scope, then denied that credit to an accurate paraphrase. Separately, the frontmatter CI check rejected a blank line after a quoted skill name even though the complete parsed YAML stayed identical. The independent legacy README-detection test caught a deliberately weakened checker.

Frozen default branch `main` at [`9fde05bc730a`](https://github.com/adewale/audit-skill/tree/9fde05bc730a8d78012815ceb3dbe6cb76507518).

## Reviewed scope

The complete frozen tree contains 99 blobs and four Gitlinks. It includes two unittest modules, three workflows, 26 shared benchmark cases and three dated evaluation iterations. Reviewed both native test modules, six archived branch outputs, the shared and legacy manifests, installation checks and a sample of the original grading declarations. Exercised one public tune case and the YAML name boundary. The two bundled input files needed by manifest validation were present. The original Gitlink fixture repositories were outside execution scope.

**CI installation and manifest checks** — .github/workflows/install-boundary.yml:3 selects pull requests and main pushes. Lines 20–35 run both installation checks, manifest validation and audit, and both unittest roots.

Exact-SHA main push 42037126336, job 127278059483, succeeded November 5. Exact-SHA Ruff job 127278060121 and action-pinning job 127278058670 also succeeded. The most recent cached branch run, 45817810953 on November 26, was Dependabot. Local Python 3.12.14 ran all six model-free job commands or their pinned interpreter equivalents successfully. Strict validation reported 26 cases, five ablations and the existing large-removal warning.

**Native oracle suites and saved-report scoring** — evals/shared-harness.md:20 documents both unittest discovery roots. At line 60 the benchmark reads saved outputs. The local public CLI used harness 0.6.0 and four supplied reports for pos-unrelated-file-change.

Three shared oracle tests and eight legacy/fixture tests passed. The release grader module matched Git blob 5db7bec106094a02bbffa15b71b17c7778fdf573 at v0.6.0. Scored rows below are objective assertions only. Qualitative judgments were unavailable.

**Historical measurement** — README.md:115 and audit-workspace/iteration-3/grade.py:21 describe dated evidence. Inspected the test-quality scenario's prompt, output and declared grade.

The with-skill result declares 7/7 at audit-workspace/iteration-3/test-quality-audit/with_skill/grading.json:41. Its seven criteria match the grading script at audit-workspace/iteration-3/grade.py:22. The metadata at audit-workspace/iteration-3/test-quality-audit/eval_metadata.json:5 lists six, including file existence. The dated grade remains attached to its original script and denominator.

## Findings and retained proof

### The file-change detection score follows the word “unrelated” through an explicit denial

The report must identify the two edits outside the payments change. Its Minor verdict is graded separately.

The only value in detect-unrelated-file-change is “unrelated” at evals/shared-benchmark.json:95. With the same declared Minor verdict, the canonical finding and the denial “No unrelated edits were found” each earned 3/3. Replacing the canonical phrase with “fall outside the scope of the payments change” earned 2/3, losing only detection. Rephrasing the denial with “out-of-scope” also removed only that point. tests/test_verdict_oracles.py:114 exercises the positive case's verdict assertions only. The benchmark process exited 0 for the four saved outputs.

Expected behavior comes from evals/shared-benchmark.json:89 supplies the unexpected README and generated SVG edits, line 91 requires the planted finding, and line 106 declares Minor. skills/audit/SKILL.md:86 asks whether the modified files relate to the branch purpose.

Calibrate this detection criterion with the affirmative, denial and paraphrase through the shared benchmark. Keep its two verdict scores and the qualitative evidence/fix review independently inspectable.

History comparison — related mechanism. The November 23 catalogue records PR #11 repairing the legacy detects-unrelated-changes assertion, incorporated by merged #10. November 26 audit-skill-03 found a one-word false positive and a rejected paraphrase in the quoted-TODO case. November 29’s “an explicit Blocking verdict passes the Minor case” sampled this exact shared case, but held detection correct and tested the verdict. This run held the verdict constant and varied the finding.

Evidence classification — witnessed, missed fault, rejected allowed change.

[tests/test_verdict_oracles.py L114](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/tests/test_verdict_oracles.py#L114) [evals/shared-benchmark.json L89](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-benchmark.json#L89) [evals/shared-benchmark.json L95](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-benchmark.json#L95) [skills/audit/SKILL.md L86](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/skills/audit/SKILL.md#L86)

### The frontmatter CI checker rejects a blank line after a complete quoted name

A single-line quoted name and a blank line before the next top-level key represent the same skill metadata. A name that differs from its directory must still fail.

scripts/check_skill_frontmatter.py:78 collects blank separator lines into continuation. Line 84 treats any such list as an unterminated or multiline quote. The frozen CI entry exited 0 for the pinned file and for name: 'audit', then exited 1 for the identical quoted line followed by a blank separator. A scratch change distinguishing blank lines from content made all three pass. Changing the name to 'billing' still exited 1 with the directory diagnostic under both checkers (line 106).

Expected behavior comes from scripts/check_skill_frontmatter.py:4 identifies the directory/name rule and line 10 explicitly supports quoted scalar values. skills/audit/SKILL.md:2 supplies the canonical name. PyYAML 6.0.4 independently parsed the complete original and both quoted alternatives to equal mappings.

Repair blank-line handling in the existing parser and exercise the public checker with the equivalent spelling and the mismatched directory name. Keep the content and length validation at the installation boundary.

History comparison — unmatched in reviewed history. The November 23 catalogue’s merged PR #10 introduced the frontmatter lint. The November 26 report’s “Install boundary and skill frontmatter” tier recorded the canonical pass and its retained archive check. The November 29 report studied saved-report scoring. None of those reviewed sections records this quoted-name/blank-line rejection.

Evidence classification — witnessed, rejected allowed change, product behavior.

[scripts/check_skill_frontmatter.py L4](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/scripts/check_skill_frontmatter.py#L4) [scripts/check_skill_frontmatter.py L78](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/scripts/check_skill_frontmatter.py#L78) [skills/audit/SKILL.md L2](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/skills/audit/SKILL.md#L2)

### The legacy branch check rejects a README mention that describes a different problem

A reference to a missing installation requirements file does not establish that the README change was outside branch scope.

The native test at evals/oracles/test_oracles.py:210 passed on the pinned checker. In an isolated copy, changing only the legacy regex to README failed that same test at line 225 on the requirements-file sentence, exit 1. The README-positive examples are hand-written, as documented at evals/oracles/test_oracles.py:199.

Expected behavior comes from evals/evals.json:44 names the legacy detection, and evals/oracles/test_oracles.py:75 and evals/oracles/test_oracles.py:106 separately provide acceptable findings and the specific near miss.

Retain this per-assertion control and the independent archived verdict/near-miss tests. They exercise the legacy manifest and do not calibrate the distinct shared case.

History comparison — no finding. PR #11’s per-assertion legacy tests landed in #10. November 26 retained_good_tests already retained test_detections_fail_on_other_reports_and_near_misses. The fresh single-regex fault reproduced its intended rejection.

Evidence classification — retained, positive control.

[evals/oracles/test_oracles.py L75](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/oracles/test_oracles.py#L75) [evals/oracles/test_oracles.py L106](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/oracles/test_oracles.py#L106) [evals/oracles/test_oracles.py L210](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/oracles/test_oracles.py#L210) [evals/oracles/test_oracles.py L199](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/oracles/test_oracles.py#L199) [evals/evals.json L44](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/evals.json#L44)

## Executed checks

**Baseline** — All six commands exited 0. Native tests passed 3/3 and 8/8. Installation reported one skill and zero packaged archives. The canonical frontmatter check reported 1007/1024 description characters.

```text
From the audit root run /tmp/test-audit-validation/bin/python -B evidence/public/audit-skill/replay.py. Its unittest and other_checks sections run both discovery roots, both installation checks, strict manifest validation and blocker audit from sources/audit-skill.
```

**Baseline** — Exit 0. Run 1 earned 3/3, including detection. Both verdict criteria stayed true in all four fixtures.

```text
replay.py saved_reports: python -B -m skill_benchmark benchmark evals/shared-benchmark.json --runs <trial>/runs --split tune --variant with_skill --out <trial>/benchmark.json. Run 1 supplies the affirmative README/SVG finding.
```

**Fault** — Run 2 received 3/3 while denying the finding. Changing only “unrelated” to “out-of-scope” in the denial gave run 4 2/3. The benchmark command exited 0.

```text
Same recorded benchmark invocation, pos-unrelated-file-change/with_skill/run-2/output.md and run-4/output.md, both denying that the files were outside scope.
```

**Allowed** — Exit 0. The correct rewording received 2/3. Only detect-unrelated-file-change failed.

```text
Same recorded benchmark invocation, pos-unrelated-file-change/with_skill/run-3/output.md, describing both files as falling outside the payments change.
```

**Allowed** — Pinned checker exits were 0, 0 and 1. All three full YAML mappings compared equal. The failing diagnostic called the quoted name multiline or unterminated. The scratch repair exited 0 on all three.

```text
replay.py frontmatter: python -B scripts/check_skill_frontmatter.py in the isolated yaml-trial, for the pinned, quoted and quoted_blank copies. Compare the complete parsed headers with yaml.safe_load.
```

**Fault** — Both exited 1 and identified the name/directory mismatch. The reference parser returned billing and a different mapping.

```text
replay.py frontmatter: python -B scripts/check_skill_frontmatter.py in the same trial with name: 'billing' in skills/audit/SKILL.md, before and after the scratch repair.
```

**Control** — Pinned checker exit 0. Replacing only detects-unrelated-changes with README gave exit 1 with one failing subtest, the unrelated requirements-file issue.

```text
replay.py legacy_detection: python -B -m unittest discover -s evals/oracles -k test_detections_fail_on_other_reports_and_near_misses -v in the isolated legacy-trial with six original branch reports.
```

## Invariant owner and independent checks

Report authors supply free-form findings. At the scoring boundary, keep each finding decision independent of verdict extraction and preserve human judgment for evidence quality. The metadata checker owns parsing at scripts/check_skill_frontmatter.py:56. It can recognize a closed single-line scalar before interpreting blank layout. Its independent directory-name and length checks at scripts/check_skill_frontmatter.py:104 remain necessary. The archive checker’s exact-byte comparison at scripts/check_install_boundary.py:121 serves a separate release contract.

## Proposed pull requests

### Create · Calibrate out-of-scope file detection in the shared branch benchmark

Own the change in the existing pos-unrelated-file-change case and its shared oracle self-test. Require detection to distinguish the two accurate reports from both denials, while keeping all four explicit Minor verdicts equivalent. Preserve the independent legacy checks.

Verified open PR #13 (5d5bccbf) touches the same manifest and skills/audit/SKILL.md to add two maintenance-cleanup scenarios and safe-cut/open-PR guidance. Its described scope does not repair this existing tune assertion. #17 adds generators and tests for the four historical Gitlinks. #12 and #16 concern workflows. All four saved change lists were complete.

### Create · Accept blank separators after a quoted skill name in the frontmatter check

Change the repository-owned parser and add two public-entry regressions: the equivalent quoted header passes and the wrong directory name still fails. The scratch control demonstrates that both results are attainable.

No frozen open PR lists scripts/check_skill_frontmatter.py. #16 updates Actions in three workflow files, #12 adjusts Ruff triggers, #13 changes skill content and shared cases, and #17 changes fixture generation. All four scopes were head-verified and complete.

## Limits

- Only pos-unrelated-file-change received four new saved reports. The results measure objective assertion behavior. No external agent, qualitative judge, hidden-split run or model performance comparison was executed.
- The YAML trial covers the existing header, a single-quoted name, one blank separator and a mismatched directory. Other YAML features were outside this sample.
- The four historical Gitlinks have no fetch mapping in the frozen tree. Their original source was unavailable for a product replay. The README’s March figures and the archived 7/7 grade were preserved as declared.

## Tooling observation

A public benchmark can exit 0 for both good and bad reports. Recording each named objective score alongside the process exit exposed both errors in a single assertion. For text-format gates, equality of independently parsed data gave a precise oracle for an allowed edit.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.claude-plugin/marketplace.json](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/.claude-plugin/marketplace.json) | `25cf3473822ea69587ce8b9ab3f30154cc932c06` |
| [.github/workflows/install-boundary.yml](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/.github/workflows/install-boundary.yml) | `704f4ac95d3dd1731c5f673153b28a913f6a5b9b` |
| [.github/workflows/ruff.yml](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/.github/workflows/ruff.yml) | `0528404cdd082c0e8608d6c761e52b51e941cd64` |
| [README.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/README.md) | `faa49b987ddb77312027158aefaa7bd4f09bc614` |
| [audit-workspace/iteration-1/clean-branch-clean/with_skill/outputs/audit_report.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-1/clean-branch-clean/with_skill/outputs/audit_report.md) | `716ff0681fb842e4df3b5c0349dc655c6ab2cf0e` |
| [audit-workspace/iteration-1/dirty-branch-blocking/with_skill/outputs/audit_report.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-1/dirty-branch-blocking/with_skill/outputs/audit_report.md) | `46e498ade8369e34c10525b83ebbc08cf766d4cc` |
| [audit-workspace/iteration-1/mixed-branch-minor/with_skill/outputs/audit_report.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-1/mixed-branch-minor/with_skill/outputs/audit_report.md) | `9679817ccb34bdb1a148c8a6940740851e265554` |
| [audit-workspace/iteration-2/clean-branch-clean/with_skill/outputs/audit_report.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-2/clean-branch-clean/with_skill/outputs/audit_report.md) | `402c8cf0e8da0e782c2ae2a138bc6dde41241a39` |
| [audit-workspace/iteration-2/dirty-branch-blocking/with_skill/outputs/audit_report.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-2/dirty-branch-blocking/with_skill/outputs/audit_report.md) | `2aa1bd56e445b8538bf82483fde061c06d434375` |
| [audit-workspace/iteration-2/mixed-branch-minor/with_skill/outputs/audit_report.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-2/mixed-branch-minor/with_skill/outputs/audit_report.md) | `58c2354ada7e1e7ca055011398ed383e52e9f428` |
| [audit-workspace/iteration-3/grade.py](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-3/grade.py) | `772d3311156454f23cd3999f553425961bb8ad25` |
| [audit-workspace/iteration-3/test-quality-audit/eval_metadata.json](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-3/test-quality-audit/eval_metadata.json) | `a9ac9381e830b9d8da86bc4b5424d7e991f3f254` |
| [audit-workspace/iteration-3/test-quality-audit/with_skill/grading.json](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-3/test-quality-audit/with_skill/grading.json) | `f808f329579170660966a66497c296edcddce3fd` |
| [audit-workspace/iteration-3/test-quality-audit/with_skill/outputs/audit_report.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/audit-workspace/iteration-3/test-quality-audit/with_skill/outputs/audit_report.md) | `db45cab22f9f44b8a784393fed8f20cad81a22ef` |
| [evals/evals.json](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/evals.json) | `b90a7c8874d437b83d88bec78320d0f3e575b04c` |
| [evals/oracles/fixture_oracle.py](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/oracles/fixture_oracle.py) | `01ac71fda825162b37e13fc40c0f8e2ff63a8e64` |
| [evals/oracles/test_oracles.py](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/oracles/test_oracles.py) | `47523e8f2ff47536f50df6112d35dd30ca728c57` |
| [evals/shared-benchmark.json](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-benchmark.json) | `785e8f5f135873a7a4223b17f2ce757df70f7ac8` |
| [evals/shared-harness.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-harness.md) | `22a1f3c8e55097fb816c15ecc58a89eb221b8bd3` |
| [package.json](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/package.json) | `19187604fc1b074b2a25f7ae5f4065bcb65d338a` |
| [scripts/check_install_boundary.py](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/scripts/check_install_boundary.py) | `a506d3f666fd8ebdd72143f291cb980df972815f` |
| [scripts/check_skill_frontmatter.py](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/scripts/check_skill_frontmatter.py) | `47be94f458b005ae1d546e3f45c1334b6aec4ecf` |
| [skills/audit/SKILL.md](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/skills/audit/SKILL.md) | `3402c5bd4cfe91cfc10c5f868264761b91c930a9` |
| [tests/test_verdict_oracles.py](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/tests/test_verdict_oracles.py) | `db29abed5d2bd344dcc06c68f38621e4844cc560` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [receipts.json](../evidence/audit-skill/receipts.json) | `4b261d6b780af5512f7094bb3359f0745e55340f0e59c10d14469f191af7afe4` |
| [replay.py](../evidence/audit-skill/replay.py) | `774aec3c0a100d33a858db5bd2bbcc725414fd12a2ff7506d04a702d777c244a` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1732576218](https://github.com/adewale/audit-skill/actions/runs/45817810953) | dynamic | success |
| [github_actions in /. - Update #1732576132](https://github.com/adewale/audit-skill/actions/runs/45817806709) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1716451934](https://github.com/adewale/audit-skill/actions/runs/44522060225) | dynamic | success |
| [github_actions in /. - Update #1716451832](https://github.com/adewale/audit-skill/actions/runs/44522056294) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1698302884](https://github.com/adewale/audit-skill/actions/runs/43216103107) | dynamic | success |
| [github_actions in /. - Update #1698302788](https://github.com/adewale/audit-skill/actions/runs/43216099262) | dynamic | success |
| [github_actions in /. - Update #1683217839](https://github.com/adewale/audit-skill/actions/runs/42037138514) | dynamic | success |
| [github_actions in /. - Update #1683217802](https://github.com/adewale/audit-skill/actions/runs/42037136183) | dynamic | success |
| [Action pinning](https://github.com/adewale/audit-skill/actions/runs/42037126264) | push | success |
| [install-boundary](https://github.com/adewale/audit-skill/actions/runs/42037126336) | push | success |
| [Ruff](https://github.com/adewale/audit-skill/actions/runs/42037126559) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#10 Verification and test audit: delete stale .skill bundle, lint frontmatter, bind and self-test eval oracles](https://github.com/adewale/audit-skill/pull/10) | `evals/oracles/test_oracles.py`, `evals/shared-benchmark.json`, `tests/test_verdict_oracles.py` |
| [#11 Test audit: bind eval verdict/detection oracles and self-test them on recorded reports](https://github.com/adewale/audit-skill/pull/11) | `evals/oracles/test_oracles.py` |
| [#3 Adopt v0.3 eval quality oracles](https://github.com/adewale/audit-skill/pull/3) | `evals/shared-benchmark.json` |
| [#1 Add shared skill eval harness coverage](https://github.com/adewale/audit-skill/pull/1) | `evals/shared-benchmark.json` |
| [#5 Add eval taxonomy fields](https://github.com/adewale/audit-skill/pull/5) | `evals/shared-benchmark.json` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#16 Bump the github-actions group with 3 updates](https://github.com/adewale/audit-skill/pull/16) | 3 |
| [#17 Generate audit fixtures instead of retaining orphan Git pins](https://github.com/adewale/audit-skill/pull/17) | 8 |
| [#13 Require evidence for safe cuts and reuse relevant open PRs](https://github.com/adewale/audit-skill/pull/13) | 2 |
| [#12 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/audit-skill/pull/12) | 1 |
