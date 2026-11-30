# Two branch cases award full objective credit for a wrong verdict or a missing finding

**Repository and scope.** `adewale/audit-skill` at `9fde05bc730a8d78012815ceb3dbe6cb76507518`. This review follows a saved branch-audit report through the shared benchmark’s `pos-unrelated-file-change` and `pos-skipped-test` cases. Both outcomes below were reproduced with the manifest’s pinned harness, version 0.6.0. [evals/shared-benchmark.json:3–16](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-benchmark.json#L3-L16)

| Transition | Owner and observable rule |
|---|---|
| Observation → finding | The branch reviewer confirms a finding from evidence and impact, can leave it suspected pending verification, or can clear it. Only confirmed findings enter the summary. [skills/audit/SKILL.md:58–68](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/skills/audit/SKILL.md#L58-L68) · [skills/audit/SKILL.md:130–150](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/skills/audit/SKILL.md#L130-L150) |
| Findings → final verdict | The reviewer ends the report with one Clean, Minor, or Blocking decision. The run saves that report as `output.md`. [skills/audit/SKILL.md:157–164](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/skills/audit/SKILL.md#L157-L164) · [evals/shared-benchmark.json:25–35](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-benchmark.json#L25-L35) |
| Saved report → assessment | The benchmark reads the file and applies separate detection and verdict checks. A qualitative judge can separately assess evidence and the proposed fix. [evals/shared-harness.md:57–70](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-harness.md#L57-L70) |

## Witnessed — an explicit Blocking verdict passes the Minor case

The case requires Minor for unrelated README and generated SVG edits. All three objective checks passed for a report that identified those edits and concluded “The verdict is **Blocking**. These are minor edits, but fix them before pushing.” The positive verdict check matched “minor” in the explanation. The check intended to reject Blocking missed the words “verdict is Blocking.” The project already treats “The verdict is Minor” as a valid way of stating a verdict in its other branch-audit evaluation. [evals/shared-benchmark.json:86–121](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-benchmark.json#L86-L121) · [evals/oracles/test_oracles.py:47–55](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/oracles/test_oracles.py#L47-L55)

The intended Minor report also earned 3/3. Changing only “The verdict is” to “Verdict:” in the wrong report reduced its score to 2/3. Removing the explanation then reduced it to 1/3, leaving only the file-change detection check green. A single operation that reads the declared final verdict could return the actual rating, missing, or conflicting. Both verdict checks could then use that result.

## Witnessed — the skipped-test case awards detection credit for a verdict alone

A saved report containing only `Verdict: **Blocking**.` passed all three objective checks, including `detect-skipped-test`. A report identifying the new `@pytest.mark.skip` and its “fix later” reason, with a request to re-enable the test, failed the detection check when it omitted a verdict. That check looks only for the words “Blocking” or “Minor.” The complete finding plus its Blocking verdict passed all three checks. [evals/shared-benchmark.json:132–168](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/evals/shared-benchmark.json#L132-L168)

Give detection credit from the report’s finding and evidence, for example an affirmative observation explaining which test was disabled. Grade the final rating independently. If a prose finding is ambiguous, the existing judge can assess its meaning. The evidence-only and verdict-only controls exercise these two decisions separately.

## Verification

From the audit workspace, the command below ran the real `benchmark` CLI against eight supplied report texts through the saved-output interface. It used local Git objects for harness commit `abd8d7d57aae788658bc293abac1dab80dfb24ac` and the unmodified manifest. It verifies the manifest blob and projects the actual per-assertion results. Model-generated output and qualitative judgments were outside this run. [Replay](../../evidence/public/audit-skill/replay.py) · [Eight observed results](../../evidence/public/audit-skill/observations.json)

```sh
python -B evidence/public/audit-skill/replay.py sources/audit-skill /tmp/adewale-skill-eval-harness-audit.git
```

The repository’s three existing verdict self-tests also passed with this harness on `PYTHONPATH`, using `python -B -m unittest discover -s tests -v` from the source directory. Their positive-case loop selects the verdict assertions and exercises fixed samples. [tests/test_verdict_oracles.py:92–123](https://github.com/adewale/audit-skill/blob/9fde05bc730a8d78012815ceb3dbe6cb76507518/tests/test_verdict_oracles.py#L92-L123)

<!-- audit-record
{"revision":"9fde05bc730a8d78012815ceb3dbe6cb76507518","read":["README.md","package.json","skills/audit/SKILL.md","evals/shared-harness.md","evals/shared-benchmark.json","evals/evals.json","tests/test_verdict_oracles.py","evals/oracles/test_oracles.py","evals/oracles/fixture_oracle.py",".github/workflows/install-boundary.yml","scripts/check_install_boundary.py","audit-workspace/iteration-2/grade.py"],"executions":["Pinned skill-eval-harness 0.6.0 benchmark on eight local saved outputs across two cases, with per-assertion results retained","python -B -m unittest discover -s tests -v with harness 0.6.0 on PYTHONPATH: 3 passed"],"findings":[{"class":"witnessed","title":"An explicit Blocking verdict passes the Minor case"},{"class":"witnessed","title":"The skipped-test case awards detection credit for a verdict alone"}]}
-->
