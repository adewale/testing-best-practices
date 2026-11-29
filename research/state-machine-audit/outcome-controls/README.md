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
