# Prompt runner outcome controls

Thirteen paired invocations exercise the public prompt-evaluation CLI. The baseline is `a14d3531f5a501a22ba0999594056dad78249179`. The runner processes the same candidate and deterministic judge response in each pair. For the workflow cases the judge reads stdin and awards credit only when it receives the expected path and full workflow text.

| Control | Baseline | Revised runner |
| --- | --- | --- |
| E75 accepted report, judge awards 4 | Final 4, exit 0 | Final 4, exit 0 |
| E75 rejected report, judge awards 4 | Final 4, exit 1 | Final 4, exit 1 |
| Out-of-range H=5 | Provisional, published H=5 | Provisional, H=null |
| Unrequested C=99, duplicate H, malformed outer JSON | Each final 4, exit 0 | Each provisional, exit 1 |
| Whitespace-only submission | Final 4, exit 0 | Provisional, judge never launched |
| Required oracle terminated by signal | Final 4, exit 1 | Provisional, oracle unavailable |
| Missing required manifest or whole directory | Both final 4, exit 0 | Both provisional, exit 1 |
| E70 YAML-only submission | Judge never launched, exit 1 | Judge receives `ci.yml`, final 4, exit 0 |
| E76 workflow present | Judge misses workflow, final 0 | Judge receives workflow, final 4 |
| E76 workflow omitted | Final 0, exit 1 | Final 0, exit 1 |

The E76 candidates have identical TypeScript files. Their saved judge prompts had identical hashes on the baseline. The revised prompts differ by the hidden workflow. These controls measure input delivery and grading decisions. Candidate generation quality and live model judgment were outside the experiment.

Run from the repository root with Python 3 and a checkout containing the baseline commit.

```sh
python3 research/state-machine-audit/outcome-controls/reproduce.py --output /tmp/prompt-outcome-comparison.json
python3 skill-development/scripts/test-run-prompt-evals.py
python3 skill-development/scripts/test-fixture-runner.py
```

The comparison retains both commands, stdout, stderr, process exits, saved result objects, judge output, prompt hashes and file inventories. Paths under each temporary suite and run directory appear as `$SUITE` and `$RUN`. The Python executable appears as `$PYTHON`. Source SHA-256 values identify the registry, rubric, fixtures and runner revisions. The test scripts additionally exercise absent and conflicting fixture declarations, positive/negative calibration group enrollment, binary/oversize input, and links out of a candidate directory. [Paired command receipts](comparison.json) · [Reproducer](reproduce.py)

The first receipts identify the initial implementation. After the subsequent decoder repairs, the same thirteen pairs were rerun on the final parser and retained every expected exit, grade and availability outcome. [Final-parser receipts and source hashes](comparison-final.json). The ordinary runner regressions also reject a second conflicting JSON grade and an unclosed grade fence, while accepting a complete grade and the supported closed-fence form.

## Preserve score precision before deciding

A separate four-pair follow-up uses checkpoint `f89e42e7` as its baseline. That reader admitted raw `H=4.0000000000000001` as 4 and raw `H=2.9999999999999999` as a passing 3. The revised decoder refuses numbers it cannot round-trip before constructing a bounded score. Both become provisional with exit 1. A legitimate fractional 3.5 still completes with exit 0, and 2.9 remains a completed failing grade with exit 1. The rule preserves numeric meaning rather than requiring identical spelling; trailing zeroes do not change a value.

[Four paired process receipts](numeric-admission.json) · [Reproducer](numeric-reproduce.py). Run `python3 research/state-machine-audit/outcome-controls/numeric-reproduce.py --output /tmp/new-score-number-comparison.json`; use a new output file. These are additional instrument controls, not four more model-quality trials.

## Check meaning across supported number backends

An additional regression initially classified `H=0e9999999999999999999` as necessarily malformed. This valid JSON number means zero. On Python 3.15.2, the C Decimal backend refuses its exponent, while the standard-library Python backend accepts it as exactly zero. Both runner outcomes correctly exit 1: the former is provisional with null grades and an unsupported-number diagnostic; the latter is a completed zero grade. Requiring a diagnostic on both implementations pinned a backend limitation rather than the scoring contract. The corrected test requires the exact response, successful command receipts and one of those two fully specified outcomes. All eleven unequivocally invalid responses still require provisional null grades.

[C backend receipt](exact-zero-native-python315.json) · [Standard-library backend receipt](exact-zero-fallback-python315.json). Both ran the whole `check_invalid_judge_receipts` function, exercising twelve real CLI/judge cases. Run the native check from the repository root as follows; add `sys.modules['_decimal'] = None` before `runpy.run_path` to exercise the supported Python fallback in a fresh process.

```sh
python3 - <<'PY'
import runpy
import sys
sys.path.insert(0, 'skill-development/scripts')
checks = runpy.run_path('skill-development/scripts/test-run-prompt-evals.py', run_name='backend-check')
checks['check_invalid_judge_receipts']()
PY
```

The production decoder is unchanged by this test repair. Differences in unsupported representation are not evidence that a score crossed the passing threshold.
