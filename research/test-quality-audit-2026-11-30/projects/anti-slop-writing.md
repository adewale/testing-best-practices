# adewale/anti-slop-writing

All 22 tests for the contributor score-delta tool passed. Its equivalence label changes when the same exact 0.05 gain is expressed from a different starting score. The independent-family minimum has an effective regression test. No historical study outcome was reassessed.

Frozen default branch `main` at [`262db2d1e387`](https://github.com/adewale/anti-slop-writing/tree/262db2d1e387de148a17bff9b39f3144915b0acb).

## Reviewed scope

The pinned tree contains 890 blobs and 16 tests/test_*.py modules. This review selected the full score_delta unittest module, the holdout CLI, its documented statistical decisions and a contributor caller that uses a 0.05 equivalence margin. Inputs were synthetic paired scores. The other 15 modules, writing doctrine and model evaluations were outside the local run.

**Scorer unit and CLI tests** — .github/workflows/validate.yml:3 selects pushes to main and pull requests. Its validate job runs python3 -m unittest discover -s tests -v at line 29. The focused local selection used -p test_score_delta.py.

The exact-SHA validate job 132651795534 in main push run 43661559069 succeeded November 15. The local frozen selection passed 22 tests on Python 3.12.14.

**Contributor holdout analysis** — scripts/candidate_studies.py:424 runs scripts/score_delta.py with --holdout-only --cluster-field family --sesoi 0.05 and saves its text. runbooks/hillclimb-skill.md:97 describes family weighting and the inspection override.

Local CLI receipts cover a fixed margin, shifted score origins, neighboring effects and five versus six independent families. The frozen validate receipt covers its selected tests. No end-to-end candidate study ran locally.

**Shared benchmark and qualitative review** — .github/workflows/validate.yml:31 runs the pinned model-free harness gate and checked-in assertion examples. evals/shared-harness.md:92 describes private holdout inputs and line 100 describes optional judging.

The enclosing exact-SHA validate job succeeded. Step logs, private prompt contents and new human or model judgments were outside this review.

## Findings and retained proof

### An exact 0.05 change can receive the equivalence label at a 0.05 margin

The confidence interval used in the two one-sided tests for equivalence must fall strictly inside the declared margin. If every family changes by exactly 0.05, every bootstrap resample has mean 0.05 and the interval touches the 0.05 margin.

The pinned CLI labeled eight 0.20 → 0.25 families EQUIVALENT, and did the same for the reversed scores at −0.05. Shifting each positive pair to 0.50 → 0.55 preserved the exact gain but produced NOT SHOWN. scripts/score_delta.py:60 reads numeric tokens as binary floats, line 154 subtracts the scores and line 238 compares the interval to the margin. The first positive difference is represented as 0.04999999999999999. tests/test_score_delta.py:155 exercises clearly inside and outside examples. Its 22-test module passed with this defect present.

Expected behavior comes from CHANGELOG.md:92 explicitly gives the open interval (-S, +S). docs/eval-null-result-literature.md:9 describes the same rule. The replay derives the point interval from the input decimal values. scripts/candidate_studies.py:424 uses the same margin in its published analysis command.

Repair the equivalence comparison and add upper- and lower-margin CLI cases. Retain values just inside and outside the margin, including pairs whose printed intervals round to the same four decimals. The shell exit reports superiority separately.

History comparison — related mechanism. The November 23 catalogue records merged PR #13 introducing strict equivalence margins and PR #19 merging the scorer tests originally proposed in #20. The November 26 anti-slop-writing-01 finding and the November 29 report concerned joining two scoring modes. Neither recorded an equivalence label changing under a shift of score origin.

Evidence classification — witnessed, product behavior, missed fault.

[docs/eval-null-result-literature.md L9](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/docs/eval-null-result-literature.md#L9) [scripts/candidate_studies.py L424](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/scripts/candidate_studies.py#L424) [tests/test_score_delta.py L155](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/tests/test_score_delta.py#L155) [scripts/score_delta.py L60](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/scripts/score_delta.py#L60) [CHANGELOG.md L92](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/CHANGELOG.md#L92)

### The fact-pair test catches an off-by-one rejection of six independent units

Six independent units clear the default minimum and remain eligible for a significance decision. Repeated observations within one pair count together.

tests/test_score_delta.py:94 builds twelve rows, groups them as six pairs and checks the real CLI for exit 0 and six clusters. In an isolated copy, changing the guard at scripts/score_delta.py:216 from < 6 to <= 6 made this test fail with child exit 2 where it expected 0. The clean test passed.

Expected behavior comes from runbooks/hillclimb-skill.md:32 sets the minimum at the default alpha. Twelve equally improving rows in six distinct pairs give six positive family means and an exact two-sided sign-flip tail of 2/64.

Retain the CLI return-code and cluster-count assertions. They protect the smallest eligible cohort independently of the decimal equivalence calculation.

History comparison — no finding. The November 23 catalogue records family/independent-unit work in PRs #26 and #27. The November 26 retained-good-tests section names tests/test_score_delta.py:94. This review independently exercised its six-unit fault.

Evidence classification — retained, positive control.

[runbooks/hillclimb-skill.md L32](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/runbooks/hillclimb-skill.md#L32) [tests/test_score_delta.py L94](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/tests/test_score_delta.py#L94) [scripts/score_delta.py L216](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/scripts/score_delta.py#L216)

## Executed checks

**Baseline** — 22 tests passed, exit 0.

```text
From the audit root, python3 evidence/public/anti-slop-writing/replay.py suite runs python3 -m unittest discover -s tests -p test_score_delta.py -v in a clean copy.
```

**Fault** — Both exact-margin fixtures printed EQUIVALENT. The separate superiority verdict accepted the positive change (exit 0) and rejected the negative one (exit 1).

```text
python3 evidence/public/anti-slop-writing/replay.py equivalence generates upper-margin.jsonl and lower-margin.jsonl and runs python3 scripts/score_delta.py FILE --holdout-only --cluster-field family --sesoi 0.05.
```

**Control** — 0.50 → 0.55 produced the same exact 0.05 gain and displayed interval as 0.20 → 0.25. This time the CLI printed NOT SHOWN. The superiority exit was 0 for both positive fixtures.

```text
python3 evidence/public/anti-slop-writing/replay.py equivalence, shifted-upper-margin.jsonl
```

**Allowed** — Effects 0.04 and 0.04999 correctly received EQUIVALENT. Effects 0.06 and 0.05001 correctly received NOT SHOWN. All four superiority exits were 0.

```text
python3 evidence/public/anti-slop-writing/replay.py equivalence, inside-margin.jsonl, outside-margin.jsonl, just-inside.jsonl and just-outside.jsonl
```

**Control** — Five families without --allow-small exited 2 at alpha 0.05 and 0.10. With --allow-small, five families printed UNDERPOWERED and p=0.0625, then REJECT/1 at 0.05 and ACCEPT/0 at 0.10. Six families at 0.10 without the override printed p=0.0312 and ACCEPT/0.

```text
python3 evidence/public/anti-slop-writing/replay.py power, five- and six-family JSONL with equal 0.25 gains
```

**Fault** — One test failed, unittest exit 1. Its child CLI gave UNDERPOWERED and exit 2 for twelve rows in six pairs.

```text
python3 evidence/public/anti-slop-writing/replay.py fault mutates only the copied six-unit guard, then runs the native module with -k six_fact_pairs_can_pass_as_six_independent_units.
```

## Invariant owner and independent checks

score_delta.py owns parsing, paired differences and the final equivalence label. Preserve enough numeric precision from the input through that comparison to recognize an exact margin irrespective of the score origin. Keep four-decimal display formatting downstream of the decision. JSON shape, finite numbers and declared family membership remain independent input checks.

## Proposed pull requests

### Create · Respect the open equivalence margin in score_delta

Fix the numeric decision in scripts/score_delta.py and extend tests/test_score_delta.py. Require the same NOT SHOWN label for both origins of an exact +0.05 change and its −0.05 mirror. Preserve the distinct verdicts at 0.04999 and 0.05001 and the separate superiority exit.

The only frozen open PR, #30, updates astral-sh/setup-uv in .github/workflows/ruff.yml and .github/workflows/validate.yml. Its head was verified and the two-path scope was complete.

## Limits

- The five-family inspection result at alpha 0.10 has two signals. runbooks/hillclimb-skill.md:35 and :99 forbid using an underpowered inspection for promotion. scripts/score_delta.py:14 specifies exit 2 only without the override, and p=0.0625 does clear 0.10. The intended shell status for a statistically positive inspection is ambiguous. The sampled candidate caller does not use --allow-small, and no promotion was observed.
- The changed equivalence label was witnessed on deterministic synthetic inputs. Recorded model judgments, private holdouts and historical study conclusions were not regraded.

## Tooling observation

For numerical checkers, test an exact documented boundary from two score origins and inspect the specific label. Here the displayed interval and superiority exit matched across the two positive inputs, while the equivalence conclusion changed.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/validate.yml](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/.github/workflows/validate.yml) | `ff9a30406206d55c6a667f6594b43ec849ff28aa` |
| [AGENTS.md](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/AGENTS.md) | `6293817d0cc98e81028b0c26e77432090f5adfb8` |
| [CHANGELOG.md](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/CHANGELOG.md) | `1d564ed7e4bde0254ebd3b8c8e533c4a52ef2e95` |
| [README.md](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/README.md) | `aecc796259163e71b23d8eaec99d23c771d46ed9` |
| [docs/eval-null-result-literature.md](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/docs/eval-null-result-literature.md) | `4d3814767c96383fb8376b72ee3541d9922589c7` |
| [docs/hillclimb-improvements.md](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/docs/hillclimb-improvements.md) | `60840920775882ea05537cd03bdd784e6e4ea98a` |
| [evals/shared-harness.md](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/evals/shared-harness.md) | `8390a96b5ba2826f0d843ed93e0c521de46c00f0` |
| [runbooks/hillclimb-skill.md](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/runbooks/hillclimb-skill.md) | `b28e860b2d0990abd13053ac822052867818f530` |
| [scripts/candidate_studies.py](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/scripts/candidate_studies.py) | `8e7b5ecd9548841ccaf18ae0a4a35d23d4c00d83` |
| [scripts/score_delta.py](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/scripts/score_delta.py) | `628d7c03f43e8c658d15841b95412d342be81d73` |
| [tests/_support.py](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/tests/_support.py) | `33b5936022d8d0ea1d14e40d53eebf8372cd83ef` |
| [tests/test_score_delta.py](https://github.com/adewale/anti-slop-writing/blob/262db2d1e387de148a17bff9b39f3144915b0acb/tests/test_score_delta.py) | `b3bb79da209c7277ba366befd0b4d34ace97ffb4` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [observed.txt](../evidence/anti-slop-writing/observed.txt) | `e72942971b407599193db676a19ed165c97851d007c9827589acc31cf9381106` |
| [replay.py](../evidence/anti-slop-writing/replay.py) | `d5a24954bd4ed1842977b4835441aff7d1e64e149f3651b3758e640dcc928af9` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in /. - Update #1733284386](https://github.com/adewale/anti-slop-writing/actions/runs/45887079949) | dynamic | success |
| [github_actions in /. - Update #1717141495](https://github.com/adewale/anti-slop-writing/actions/runs/44603164555) | dynamic | success |
| [Validate](https://github.com/adewale/anti-slop-writing/actions/runs/43661559069) | push | success |
| [Action pinning](https://github.com/adewale/anti-slop-writing/actions/runs/43661559083) | push | success |
| [Ruff](https://github.com/adewale/anti-slop-writing/actions/runs/43661559084) | push | success |
| [install-boundary](https://github.com/adewale/anti-slop-writing/actions/runs/43661559101) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#2 Harden the hillclimb loop: held-out gate, statistical CI, runner, and scored baseline](https://github.com/adewale/anti-slop-writing/pull/2) | `scripts/score_delta.py` |
| [#13 Stop-slop ablation: reject two borrowed ideas, add equivalence/saturation tooling and eval coverage](https://github.com/adewale/anti-slop-writing/pull/13) | `scripts/score_delta.py` |
| [#19 Replicate the earned-antithesis finding, enforce skills-ref in CI, and unit-test the eval tooling (fixes three tooling bugs)](https://github.com/adewale/anti-slop-writing/pull/19) | `tests/test_score_delta.py` |
| [#20 Test audit: unit-test the eval gate, grader, oracle and validators; fix three tooling bugs](https://github.com/adewale/anti-slop-writing/pull/20) | `scripts/score_delta.py`, `tests/test_score_delta.py` |
| [#26 Repair eval validity and retract the statistical proof claim](https://github.com/adewale/anti-slop-writing/pull/26) | `tests/test_score_delta.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#30 Bump astral-sh/setup-uv from 10.3.3 to 10.4.0 in the github-actions group](https://github.com/adewale/anti-slop-writing/pull/30) | 2 |
