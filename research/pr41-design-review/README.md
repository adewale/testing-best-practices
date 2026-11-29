# PR41 design-review follow-up

This responds to the [design feedback on PR41](https://github.com/adewale/testing-best-practices/pull/41#issuecomment-7264016114) against `7eee5d999e39b581679a68cc4a94d4fb0de5612f`. Skill 0.3.5 narrows the default audit and gives each grading decision one declared evidence source. These are controlled instrument checks. No new live-model comparison or skill-performance gain is claimed.

## Changes and evidence

| Feedback | Result | Evidence |
|---|---|---|
| Ordinary Assess launches an open-ended state audit | State analysis now requires an explicit request or a selected state-related defect. | [Assess route](../../testing-best-practices/SKILL.md#assess-mode) |
| State guidance has no behavioral cases | E80–82 exercise a mutable alias, a lost update and a stale completion through public APIs. | [12 controls / 36 implementation runs](state-eval-controls.json) |
| Hand-written graphs are a weaker installed mechanism | The helper and its example now live in research. Complementary trace coverage is aggregated independently of model coverage. | [Baseline exit 3 / revised exit 0](complementary-traces.json) · [Research helper](../state-machine-audit/STATE-MAP.md) |
| E75 guesses the outcome from prose | The prompt requests `report.json`; the oracle compares its verdict, exit status and unverified checks to the supplied log. Optional prose belongs to rubric H. | [Before](e75-before.json) · [Initial JSON calibration](e75-after.json) · [Final numeric-meaning controls](e75-numeric-meaning.json) |
| Stdout logs compete with the judge's grade | Default judges write one JSON object to `$PROMPT_EVAL_GRADE_FILE`; stdout/stderr are diagnostics. Explicit `--judge-stdout-cmd` accepts only a complete single JSON object. | [Runner regression checks](../../skill-development/scripts/test-run-prompt-evals.py) |
| Intake treats generated caches as answer files | Each registry row declares required and optional submission globs. Judge and oracle receive one owned snapshot of admitted UTF-8 files. | [197 admitted samples / one intentional unavailable sample](intake-audit.json) · [Audit reproducer](audit-intake.py) |
| E74 misses shared fixtures and trusts a candidate-written property | Remove the observer and JUnit-property authority. Require equivalent implementations and opposite rank probes whose ordinary mock-visible SQL and arguments agree. | [Same candidate bytes, both before/after defects](e74-before-after.json) |
| Dependency expectations are unstated | Behavioral prompts explicitly support pytest, the standard library and supplied fixture modules. Third-party plugins are disabled. | E08, E33, E74, E79 and E80–82 prompts |
| Every timeout becomes unavailable | A supervisor distinguishes expiry during an active test item from collection, container startup or transport failure. A test-item timeout rejects a correct implementation and detects a fault. | [Real child-process controls](behavioral-timeouts.json) |
| Evidence obscures implementation review | `.gitattributes` folds raw receipts and archives; reports and code remain visible. PR description links and its grouped review map use immutable commit URLs. | [Attributes](../../.gitattributes) · [PR41](https://github.com/adewale/testing-best-practices/pull/41) |

The state controls accept a public behavioral regression on fixed and equivalent code and reject its seeded bug. Starting suites and mock-only tests miss the bugs; private-storage assertions reject the equivalent implementation. [Docker-backed normal prompt-runner contrast](state-isolated-prompt-evals.json).

The first E75 JSON implementation unnecessarily required the Python integer decoding class. The final oracle preserves numeric meaning with exact decoding: `2`, `2.0` and `2e0` describe the same exit status, while `2.0000000000000001` does not. All 13 final fixture controls and 19 numeric probes matched expectations. The initial stricter instrument receipt is retained separately. This changes the objective task format; it does not improve or regrade the historical model attempts.

The input audit checks admitted bytes against the original authored sample bytes, including hidden workflows. Runtime/cache files are listed separately and are not graded. A required-file failure is unavailable input, not an invented final score. A grader cannot credit an undeclared bystander file because it never receives it.

## Replays and limits

The [13 paired runner controls](runner-paired-controls.json) freeze their task, oracle and candidate inputs at `a14d3531f5a501a22ba0999594056dad78249179`. The current runner receives explicit fixture and submission enrollment. Its deterministic judge writes to the designated file; the historical runner receives the same reply on stdout. E75's frozen prose task isolates runner changes from the new JSON-task calibration. The [four numeric pairs](numeric-paired-controls.json) retain `f89e42e7` as their runner baseline. Both sets preserved the expected acceptance, rejection and availability outcomes. Their live reproducers are under [outcome-controls](../state-machine-audit/outcome-controls/README.md).

The complete local non-model gate passed with Python 3.15.2 and the qualified Go toolchain. [Local gate log](integrated-gates.log). The final E75 numeric follow-up then passed its focused fixture controls. The standard-library Decimal fallback also passed the runner's invalid-grade and exact-zero controls. [Fallback result](fallback-grade-controls-pass.log). Final hosted validation belongs to the PR's actual head.

The Docker diagnostic first ran out of disk while copying an image; that attempt remains [unavailable](behavioral-isolated-unavailable.json). After removing rebuildable caches, the same diagnostic [passed](behavioral-isolated-pass.json), including a file-backed SQLite wrapper and fault-timeout controls. Source, historical evidence and current test dependencies were preserved. One earlier fixture-only run selected an unrelated `/usr/bin/go`; the integrated gate used the qualified Go executable.

E74 establishes a differential behavioral result. Arbitrary Python can inspect fixture internals or manipulate its own pytest process; this is not a proof against hostile interpreter tampering. The supervisor measures a suite-wide deadline and observes whether a test item, including setup/teardown, is active. It does not identify a particular assertion as the cause. Collection and infrastructure timeouts remain unavailable.

The optional archive reduction was left out. The retained 11.5 MB of archives contain prepared evaluators, controls and subject packets as well as pinned source. Fetching Git commits alone has not been verified as a replacement for those exact inputs. Their historical bytes and archive manifests remain intact.

## Reproduce

Install the development requirements and use the documented Go, Node and Docker runtimes. Use fresh output paths; the replay helpers refuse to overwrite retained receipts.

```sh
python3 skill-development/scripts/check-all.py
python3 skill-development/scripts/test-behavioral-oracles.py --isolated
python3 research/pr41-design-review/audit-intake.py
TBP_TRUSTED_FIXTURE_SELF_TEST=1 python3 research/pr41-design-review/replay-state-controls.py --output /tmp/new-state-controls.json
python3 research/pr41-design-review/replay-staged-state.py --output /tmp/new-staged-state.json
```

The staged state replay needs `tbp-behavioral-oracles:local`, built with the repository's behavioral-oracle Dockerfile. Source checkouts and runtime installations recorded in raw receipts keep their original audit-machine paths; substitute the stated local runtime when reproducing elsewhere.
