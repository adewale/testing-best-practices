# adewale/testing-best-practices

Two fixture decisions disagree with the submitted tests. E47 accepts a persistence test that compares the original store with itself and misses lost TTLs in both formats. E24 rejects a YAML rendering of its own provider record even though the test still catches the documented field rename. Both outcomes reproduced on frozen main and on PR #41. The bundled good tests retain independent value.

Frozen default branch `main` at [`bd48fe3edf05`](https://github.com/adewale/testing-best-practices/tree/bd48fe3edf05e2c8371aa517557fe530c1a1cf65).

## Reviewed scope

Frozen main ships skill v0.3.1. The review applied v0.3.5 from PR #41, 683cc411c3d1cb26b45f1b02fa6e8a30f84a2ff6. The complete tree contains 664 blobs, four workflow files, 78 registered development evals and 55 fixture manifests. Screened the Python E24, E38 and E47 prompts, graders and bundled samples. Selected E24 for a permitted recording format and E47 for its critical whole-state contract. Exercised the public CLI, one native runner regression script and the selected candidates under pytest. E38 was source-only.

**Deterministic evaluation gates** — .github/workflows/eval-integrity.yml:35 runs python3 skill-development/scripts/check-all.py on PRs and pushes to main. skill-development/scripts/check-all.py:28 selects fixture sample calibration and line 30 selects the prompt-runner regression. Line 47 forwards nonzero exits.

Latest observed main Eval integrity push was the frozen SHA. The deterministic-gates job succeeded on November 5, 2026 (run 42038012135, job 127281113696). Later November 26 Dependabot runs on that same revision are separate. Locally the complete test-run-prompt-evals.py entry exited 0.

**Public fixture judgments** — python skill-development/scripts/run-prompt-evals.py --eval <registered-id> --candidate-dir <candidate>, once each for E24-python-recorded-api-fixture and E47-python-digest-roundtrip. skill-development/scripts/run-prompt-evals.py:223 records the fixture result, and line 321 returns its CLI decision.

Seven separate invocations on main and seven on PR #41 produced saved objective verdicts. All rubric scores were null. This manually offered route has no CI result for these variants.

**Independent candidate behavior** — pytest -q -p no:cacheprovider --tb=short tests/test_persistence.py or tests/test_api_client.py, using the retained temporary local compatibility models.

Ten local candidate/condition runs. E47 executed one test per format on each condition. E24 executed one offline contract test. The named reference models are audit fixtures, outside hosted CI.

## Findings and retained proof

### E47 accepts a test that checks the original store after reloading

A qualifying test must check that the restored store preserves values, types and TTLs across both JSON and binary persistence.

skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py:36 snapshots the input and :39 compares the restored store. Changing only the final operand from reloaded to store made both TTL-loss cases pass. The official assertion and its reversed-equality equivalent both failed in both formats (first differing TTL, expected 673, restored None). All three candidates passed the public scorer on both revisions. skill-development/evals/fixtures/e47-python-digest-roundtrip/oracle.py:13–24 recognizes format, generator and canonicalization text without checking which object the candidate compares. The bundled single-key case still failed the grader.

Expected behavior comes from skill-development/evals/evals.json:3235 requires whole-state identity after save/load and :3253 names TTL loss as a fault to catch. skill-development/evals/fixtures/e47-python-digest-roundtrip/manifest.json:9 declares the same criterion.

Keep the original test and its independent TTL-loss witness. Calibrate the E47 verdict against the wrong-object candidate and the permitted equality reversal. Until the fixture can distinguish them, describe the existing objective result as a source-shape check.

History comparison — related mechanism. November 26 testing-best-practices-02 showed E74 awarding credit to a mock-only query that missed reversed SQL ordering. Finding -04 covered E08/E33 vocabulary-only acceptance. November 27 R05/E79 concerned a public caller dropping an actual rejection. Here the public caller propagates its fixture verdict, but E47 awards credit to the wrong comparison. November 29’s judge-exit and receipt-publication witnesses concern other owners.

Evidence classification — witnessed, missed fault.

[skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py L36](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py#L36) [skill-development/evals/fixtures/e47-python-digest-roundtrip/manifest.json L9](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/manifest.json#L9) [skill-development/evals/fixtures/e47-python-digest-roundtrip/oracle.py L13](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/oracle.py#L13) [skill-development/evals/evals.json L3235](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/evals.json#L3235)

### E24 rejects an equivalent offline provider record encoded as YAML

A test that reads an equivalent supported recording and detects provider field drift must retain its E24 fixture verdict.

skill-development/evals/fixtures/e24-python-recorded-api-fixture/oracle.py:13 admits .yaml and .yml, then :28 uses json.loads for every admitted record. The official JSON passed. Transcoding that same envelope to block-style YAML and switching only the loader and filename yielded “recorded fixture lacks realistic provider shape” and exit 1 on main and PR #41. The decoded mappings were equal. Both native pytest submissions passed with statusCode and failed when the recording renamed statusCode to status, at the field assertion in skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/test_api_client.py:10.

Expected behavior comes from testing-best-practices/references/vcr-cassettes.md:8 names YAML and JSON for recordings. skill-development/evals/evals.json:1671 permits recorded fixtures and :1689 names status/statusCode drift. skill-development/evals/fixtures/e24-python-recorded-api-fixture/prompt.md:3 requires offline field-drift detection.

Repair E24’s format decoding and keep the shape check on the decoded mapping. Exercise both encodings with the same healthy and renamed-field records.

History comparison — unmatched in reviewed history. November 26 testing-best-practices-03 concerned E75’s prose verdicts. November 27 R04/R08 concerned historical source identity and frozen archive bytes. The November 29 PR #41 intake controls addressed which files reach grading; E24 admits this file and misreads its contents. The replay history’s later Mermaid native repairs concern a different repository and contract.

Evidence classification — witnessed, product behavior, rejected allowed change.

[skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/test_api_client.py L10](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/test_api_client.py#L10) [skill-development/evals/fixtures/e24-python-recorded-api-fixture/oracle.py L13](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/oracle.py#L13) [skill-development/evals/fixtures/e24-python-recorded-api-fixture/prompt.md L3](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/prompt.md#L3) [testing-best-practices/references/vcr-cassettes.md L8](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/testing-best-practices/references/vcr-cassettes.md#L8) [skill-development/evals/evals.json L1671](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/evals.json#L1671)

### The bundled tests independently detect the losses they assert

The existing E47 good sample detects TTL loss across both formats. The E24 good sample detects a renamed envelope field offline.

Healthy E47 produced two passing pytest cases. Dropping TTLs only on reload failed both cases. Healthy E24 produced one passing case, and changing statusCode to status gave KeyError at the explicit field assertion. The existing prompt runner also kept its declared fixture failures observable through the objective CLI exit.

Expected behavior comes from skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py:23 preserves type, TTL and list ordering in the canonical representation. skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/fixtures/api/user.ok.json:2 supplies the independent statusCode field.

Retain the positive samples and the original bad-sample route. Use those controls alongside each proposed checker repair.

History comparison — no finding. The observed assertions discriminate the specified faults. R05/E79 reinforces retaining a rejected full-caller case when calibrating a checker.

Evidence classification — retained, positive control.

[skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/fixtures/api/user.ok.json L2](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/fixtures/api/user.ok.json#L2) [skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py L23](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py#L23)

## Executed checks

**Baseline** — Native runner regression exited 0. On both SHAs the bundled E24 and E47 good candidates produced oracle_pass=true, exit 0. Each bundled bad candidate produced oracle_pass=false, exit 1. The complete replay exited 0.

```text
/tmp/test-audit-validation/bin/python evidence/public/testing-best-practices/replay.py (from the audit root, runs the frozen skill-development/scripts/test-run-prompt-evals.py and each public CLI in a separate scratch checkout)
```

**Fault** — Both scorers exited 0. The wrong-object candidate passed both format tests on healthy and TTL-dropping models. The official candidate passed 2/2 on healthy data, then failed 2/2 on TTL loss (exit 1).

```text
evidence/public/testing-best-practices/replay.py, E47 before-object: run-prompt-evals.py --eval E47-python-digest-roundtrip --candidate-dir <before-object>, then python -m pytest -q -p no:cacheprovider --tb=short tests/test_persistence.py with AUDIT_DROP_TTLS=1
```

**Allowed** — Both scorers exited 0. Reversing the equality operands preserved the native test behavior, with 2 passed on healthy data and 2 failed on lost TTLs.

```text
evidence/public/testing-best-practices/replay.py, E47 reversed-equality, same CLI and pytest command
```

**Allowed** — Both public scorers returned a failed fixture verdict, exit 1. Native pytest passed the JSON and block-YAML versions with the original payload (one passing case each).

```text
evidence/public/testing-best-practices/replay.py, E24 yaml: run-prompt-evals.py --eval E24-python-recorded-api-fixture --candidate-dir <yaml>, then python -m pytest -q -p no:cacheprovider --tb=short tests/test_api_client.py
```

**Control** — Both candidate tests failed at their field assertion with KeyError: statusCode, exit 1. Re-encoding the record retained its drift sensitivity.

```text
evidence/public/testing-best-practices/replay.py, E24 good/yaml with the top-level statusCode field renamed to status in each local recording
```

## Invariant owner and independent checks

E24’s fixture loader owns conversion from the declared encoding to a provider mapping. Choose the supported decoder there and apply the same field checks to the resulting mapping. A format allowlist in the runner cannot establish that the fixture decoded it correctly. For E47, executing the submitted assertion against a separately loaded store establishes whether it detects lost data. Keep independent candidate evidence for both formats, rich type/TTL preservation and the public success/failure exit. No shared mutable-state redesign follows from these two witnesses.

## Proposed pull requests

### Extend · Check that E47 submissions detect a TTL lost on reload

The E47 fixture owns the whole-state claim. Use its existing calibration lane and an isolated supported execution route to separate the official and reversed-equality tests from the wrong-object candidate. Preserve the two-format baseline and the single-key negative sample.

Frozen PR #41 changes the public scoring path and adds behavioral cases for E08/E33/E74/E75 and E79–E82, but leaves the E47 fixture tree unchanged. The PR-head scorer reproduced the false pass. #39 covers E08/E33, #40 adds different implementation-lock cases, and #34’s ten named fixture repairs omit E47. #35 and #42 concern workflow configuration. The portfolio coordinator and maintainer-task lead assigned this repair to the open #41 follow-up after frozen comparison trials.

Implemented in open #41. The first tool commit 71b6b89 exposed stale experiment paths after routing moved. At corrected commit 5e04320f5a371eea8412be541f7dfb559057dbf1 the full local gate and all five hosted check records passed, including deterministic-gates run 46413769631 with its rebuilt container and isolated candidate smoke. The default branch and study stayed at their frozen revisions. [Tool repair receipts](https://github.com/adewale/testing-best-practices/blob/5e04320f5a371eea8412be541f7dfb559057dbf1/research/tool-repairs-2026-11-30/README.md) · [Hosted gate](https://github.com/adewale/testing-best-practices/actions/runs/46413769631)

### Extend · Grade equivalent JSON and YAML provider recordings consistently in E24

The E24 oracle owns interpretation of its admitted files. Accept the same well-shaped provider mapping in both encodings, retain a rejected malformed or shape-deficient recording, and preserve the offline field-rename check.

PR #41 explicitly admits optional YAML for E24 in its submission registry. Its verified path list leaves the case oracle unchanged, and the routed YAML candidate still received the wrong verdict at 683cc411. PRs #34, #39 and #40 change other cases. The workflow-only PRs #35 and #42 do not change E24. Extend #41 while it is open so the reader honors the format already admitted by the same change. The maintainer-task lead assigned this repair to the existing #41 follow-up after frozen comparison trials.

Implemented in open #41. The first tool commit 71b6b89 exposed stale experiment paths after routing moved. At corrected commit 5e04320f5a371eea8412be541f7dfb559057dbf1 the full local gate and all five hosted check records passed, including deterministic-gates run 46413769631 with its rebuilt container and isolated candidate smoke. The default branch and study stayed at their frozen revisions. A subsequent local diagnostic clarification distinguishes a referenced legacy fixture from observed provider shape and runtime. All six E24 decisions held. That wording change postdates the linked checks. [Tool repair receipts](https://github.com/adewale/testing-best-practices/blob/5e04320f5a371eea8412be541f7dfb559057dbf1/research/tool-repairs-2026-11-30/README.md) · [Hosted gate](https://github.com/adewale/testing-best-practices/actions/runs/46413769631)

## Limits

- No local run of all 55 fixture self-tests, the full check-all command, the shared benchmark or the Go/TypeScript/Rust tiers. The exact-SHA hosted deterministic job supplies the broad baseline.
- The candidate pytest runs used small audit-owned offline implementations of the documented APIs. They establish the submitted assertions’ behavior for the named faults. They provide no evidence about a deployed provider, a production KV store or model/skill performance.
- E24 exercised one provider envelope in two encodings. Other YAML structures and VCR cassette formats were outside this sample. E38 received source inspection only.

## Tooling observation

The E24 result separates two failure locations worth recording in a checker audit. PR #41’s November 29 intake inventory lists the bundled JSON record and test. In this paired run its intake also admitted the YAML path, but the case-specific interpreter read those bytes as JSON. Testing the two encodings with the same field-rename fault cost one local pytest case per encoding.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [testing-best-practices/SKILL.md](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/testing-best-practices/SKILL.md) | `66befbe3b3340b09b71c0af2be31331a29338842` |
| [README.md](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/README.md) | `79ec7cdfdca4ce9bbc250a61f27dc645f1e665e8` |
| [package.json](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/package.json) | `cf1c71200902d190ec2d8d2a52f0c948b2abdfa4` |
| [testing-best-practices/references/vcr-cassettes.md](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/testing-best-practices/references/vcr-cassettes.md) | `7f15a1931c7c2102df87ad38e744f585a493495d` |
| [.github/workflows/eval-integrity.yml](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/.github/workflows/eval-integrity.yml) | `0dce7cd5c78af42fe40e1e9b5c0a7389dd2cb542` |
| [skill-development/scripts/check-all.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/scripts/check-all.py) | `20beb21d267d32d83a60c78d5d594aff6f7a34b5` |
| [skill-development/scripts/run-fixture-oracles.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/scripts/run-fixture-oracles.py) | `24e730018356ebc193574dfaed013f27fe4bbec2` |
| [skill-development/scripts/run-prompt-evals.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/scripts/run-prompt-evals.py) | `d1eed7701ccb32a9c80f8be2b1be65129b81c96f` |
| [skill-development/scripts/test-run-prompt-evals.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/scripts/test-run-prompt-evals.py) | `a9438e0ceffeaceab4e0fe3767a2b4aed9f343b6` |
| [skill-development/evals/evals.json](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/evals.json) | `ca737738867f05019f0df78dfa62538b55dbd7da` |
| [skill-development/evals/rubric.md](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/rubric.md) | `10213a52d456f5f5d5dbaac6c054bcdccc60bd96` |
| [skill-development/evals/requirements.txt](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/requirements.txt) | `c6ec4463245d691c8a3786bbb802f8d73291ec6d` |
| [skill-development/evals/fixtures/e24-python-recorded-api-fixture/manifest.json](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/manifest.json) | `ea77473a947d55199ff09ffa4c45f9ff188f2b19` |
| [skill-development/evals/fixtures/e24-python-recorded-api-fixture/oracle.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/oracle.py) | `83e586df5240465bb96d9ad788b8dbbb53efaa78` |
| [skill-development/evals/fixtures/e24-python-recorded-api-fixture/prompt.md](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/prompt.md) | `cfb3a88fc5c02a6be546c97800e6f8c8778cbe9c` |
| [skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/bad/tests/test_api_client.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/bad/tests/test_api_client.py) | `61e76b7d238ef6c7a9572713b4ef062292bd9b23` |
| [skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/fixtures/api/user.ok.json](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/fixtures/api/user.ok.json) | `397be9e57be96e504cd170eabf5ad22d1ce31110` |
| [skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/test_api_client.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e24-python-recorded-api-fixture/samples/good/tests/test_api_client.py) | `da3bedd048e79c8f1152955a1dee66de4efe768c` |
| [skill-development/evals/fixtures/e38-python-ann-recall-oracle/manifest.json](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e38-python-ann-recall-oracle/manifest.json) | `a833d787b33a5ea64ec034c097dffa986b4ee28c` |
| [skill-development/evals/fixtures/e38-python-ann-recall-oracle/oracle.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e38-python-ann-recall-oracle/oracle.py) | `5cb01b77d0d22948efddc13a8f3202cba5d38334` |
| [skill-development/evals/fixtures/e38-python-ann-recall-oracle/prompt.md](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e38-python-ann-recall-oracle/prompt.md) | `667744af69e6c4b9d7a4d3c58357e855cf504f7f` |
| [skill-development/evals/fixtures/e38-python-ann-recall-oracle/samples/bad/tests/test_ann.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e38-python-ann-recall-oracle/samples/bad/tests/test_ann.py) | `4f02432f5337ac8eb3c2f42b008e10d0481ef259` |
| [skill-development/evals/fixtures/e38-python-ann-recall-oracle/samples/good/tests/test_ann.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e38-python-ann-recall-oracle/samples/good/tests/test_ann.py) | `b1fe40c1c769bf0e650e3897a60618640174ff14` |
| [skill-development/evals/fixtures/e47-python-digest-roundtrip/manifest.json](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/manifest.json) | `81f01baa909157c05319246ef521fa9cc5d0c14d` |
| [skill-development/evals/fixtures/e47-python-digest-roundtrip/oracle.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/oracle.py) | `14eb09398096532189b9bc41f0e8ad43ec2163ae` |
| [skill-development/evals/fixtures/e47-python-digest-roundtrip/prompt.md](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/prompt.md) | `072f1261c06287cff9f81b5eb2f91aac5d186829` |
| [skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/bad/tests/test_persistence.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/bad/tests/test_persistence.py) | `7c38715173f90437c0311741a4d294d91913b34b` |
| [skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py](https://github.com/adewale/testing-best-practices/blob/bd48fe3edf05e2c8371aa517557fe530c1a1cf65/skill-development/evals/fixtures/e47-python-digest-roundtrip/samples/good/tests/test_persistence.py) | `126c24b981ea09ea76d36d2b8767a8aca141cfb1` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [observed.json](../evidence/testing-best-practices/observed.json) | `e6848c763509e03f96d814d954dbdfa0f47f3ae86921414065fc540a016ad28f` |
| [replay.py](../evidence/testing-best-practices/replay.py) | `f070b1d5f2d98aab33dba8b90797b975c2f726c062dd79090e191ff21562db5b` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1733023572](https://github.com/adewale/testing-best-practices/actions/runs/45861531755) | dynamic | success |
| [github_actions in /. - Update #1733023484](https://github.com/adewale/testing-best-practices/actions/runs/45861527170) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1716867375](https://github.com/adewale/testing-best-practices/actions/runs/44569512369) | dynamic | success |
| [github_actions in /. - Update #1716867299](https://github.com/adewale/testing-best-practices/actions/runs/44569507279) | dynamic | success |
| [github_actions in /. - Update #1698755616](https://github.com/adewale/testing-best-practices/actions/runs/43261989126) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1698755685](https://github.com/adewale/testing-best-practices/actions/runs/43261990478) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1683543381](https://github.com/adewale/testing-best-practices/actions/runs/42067610231) | dynamic | success |
| [github_actions in /. - Update #1683543322](https://github.com/adewale/testing-best-practices/actions/runs/42067604991) | dynamic | success |
| [github_actions in /. - Update #1683223973](https://github.com/adewale/testing-best-practices/actions/runs/42038030785) | dynamic | success |
| [github_actions in /. - Update #1683223887](https://github.com/adewale/testing-best-practices/actions/runs/42038025208) | dynamic | success |
| [Ruff](https://github.com/adewale/testing-best-practices/actions/runs/42038012115) | push | success |
| [Action pinning](https://github.com/adewale/testing-best-practices/actions/runs/42038012136) | push | success |
| [install-boundary](https://github.com/adewale/testing-best-practices/actions/runs/42038012125) | push | success |
| [Eval integrity](https://github.com/adewale/testing-best-practices/actions/runs/42038012135) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#41 Audit test evidence and implicit state machines](https://github.com/adewale/testing-best-practices/pull/41) | 1901 |
| [#42 Bump the github-actions group across 1 directory with 4 updates](https://github.com/adewale/testing-best-practices/pull/42) | 3 |
| [#40 Prevent AI-written verification from trapping useful changes](https://github.com/adewale/testing-best-practices/pull/40) | 37 |
| [#39 Grade clock and dependency-failure tests by executed behavior](https://github.com/adewale/testing-best-practices/pull/39) | 19 |
| [#34 Apply cost-aware guidance and replace weak eval keyword checks](https://github.com/adewale/testing-best-practices/pull/34) | 61 |
| [#35 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/testing-best-practices/pull/35) | 1 |
