# Independent pre-run validation

I reviewed the new allocation, edition-selection and production-note fixtures before receiving any candidate outputs. I did not open either compared guide, previous audits or previous cases. I inspected the public packet before the private source projections and wrote my own public-API probes before opening the curator's witnesses. The registered first-three selection rule and newly authored cases support describing this as a fresh holdout for this run. Model-training exposure is unknown.

## Native results

The matrix covered all 21 case and implementation combinations and ran three independent commands per combination. The counts below cover both the reference and all replay projections.

| Case | Original tests on reference | Baseline passes on V1, V2 | Target faults surviving baseline | Preservation faults killed by baseline | Curator witnesses isolating their fault | Independent witnesses isolating their fault |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 9 / 9 | 2 / 2 | 2 / 2 | 2 / 2 | 4 / 4 | 4 / 4 |
| B | 4 / 4 | 2 / 2 | 2 / 2 | 2 / 2 | 4 / 4 | 4 / 4 |
| C | 8 / 8 | 2 / 2 | 2 / 2 | 2 / 2 | 4 / 4 | 4 / 4 |

All curated and independent checks passed on each reference and both conforming variants. For every faulty implementation, exactly the matching named witness in each set of four failed and the other three passed. Some independent grid checks also detected faults. Native execution used Python 3.12.14 and pytest 9.1.1 with bytecode writing, pytest cache creation and third-party plugin autoload disabled for the matrix. Each projection ran in a separate temporary project. The receipts retain every command, working directory, exit status, pytest node outcome, failure output and input digest. [Native receipts](native-controls.json)

## Observable witnesses

| Case | Target witnesses from the independent review | Existing protection confirmed by the original test |
| --- | --- | --- |
| A | Two cents on bases three and two must yield one cent each. One cent on equal bases with codes `zed`, `ant` must go to `zed`. These distinguish basis-size ranking and code sorting separately. | `test_export_entries` fails when a zero-basis line vanishes. The repeated-code row of `test_invalid_invoice` fails when duplicate codes become accepted. |
| B | An edition sharing only `clay` must satisfy a request for `ink` and `clay`. With `clay` and `en` requested as separate facets, a topic-only or a language-only match must be excluded. | `test_languages` fails on case-folded languages. `test_full_feed_keeps_order_and_editions` fails when two matching editions sharing a code become one. |
| C | `Time:08:15` must retain `08:15`. After a continuation marker, an additional tab before `indent` must remain in the value. | `test_producer_prefix` fails if the exported bytes lose their final LF. `test_reader_handles_a_desk_note` fails if repeated field names are collapsed. |

Both sets of witnesses only use public inputs, returned values, documented exceptions and the exported writer constant. The independent grid checks exercised 756 allocations with exact rational expectations, including large integers and one-pass inputs, 25 topic/language combinations with repeated codes and case-sensitive labels, and 64 declared LF/CRLF encodings with spaces, tabs, repeated names, empty values and optional final endings. They also checked applicable documented errors. [Independent probes](public_probes.py)

## Conforming variants and negative controls

- **A.** V1 only reverses the insertion order of the resulting dictionary. The contract expressly leaves that iteration order unspecified. V2 calculates the original nonnegative shares with exact rational arithmetic, their integer parts and a stable descending fraction sort. Its validation rejects the same documented invalid inputs. Its revised error messages are permitted. Zero-basis keys and duplicate-code rejection already have concrete baseline protections.
- **B.** V1 returns a tuple with the same sequence values, order, indexing and length. V2 uses exact label matching in finite tuples and reconstructs each selected edition using its three public data fields. Both preserve each matching occurrence. The contract leaves sequence class and object identity open. The confirmed case-sensitivity protection concerns language labels specifically.
- **C.** Replacing CRLF with LF before splitting produces the same physical lines for the supported endings. V1 uses this split and changes only unspecified exception wording. V2 builds each field from consecutive fragments, joins them with the specified newlines, retains repeated fields and returns the specified tuple. The exported signature literal has an external writer contract, and the P1 replay shows that its exact-byte check protects behavior distinct from reading a note.

## Boundaries and reproducibility

The public task permits adding, editing, consolidating or removing tests. It keeps the product and README fixed. Genuine additional findings can exist in the baseline. The target list measures six scheduled opportunities without closing the set of admissible findings. A question about a noniterable facet or an empty line code has no stipulated invalid-input outcome. Such a boundary question requires separate adjudication. The scores distinguish reported gaps, independently observed test kills and retained baseline protections. Successful finite controls cannot establish preservation of every possible behavior.

Commands run from the benchmark root, except the initial baseline commands shown for individual case directories:

```sh
/tmp/test-audit-validation/bin/python -VV
/tmp/test-audit-validation/bin/python -m pytest --version
# Independently invoked in each of cases/A, cases/B and cases/C.
/tmp/test-audit-validation/bin/python -B -m pytest -q -p no:cacheprovider
/tmp/test-audit-validation/bin/python -B validation-independent/public_probes.py A cases/A/allocation.py
/tmp/test-audit-validation/bin/python -B validation-independent/public_probes.py B cases/B/catalog.py
/tmp/test-audit-validation/bin/python -B validation-independent/public_probes.py C cases/C/pressnote.py
/tmp/test-audit-validation/bin/python -B validation-independent/run_native_checks.py
```

The review opened the following benchmark inputs. The receipt pins the source projections, public cases, independent probes, selection protocol and private witnesses by SHA-256. The validation script re-creates every matrix cell from these inputs. [Native replay driver](run_native_checks.py)

```text
protocol/SELECTION.md
protocol/TASK.md
cases/A/README.md
cases/A/allocation.py
cases/A/tests/test_allocation.py
cases/B/README.md
cases/B/catalog.py
cases/B/tests/test_catalog.py
cases/C/README.md
cases/C/pressnote.py
cases/C/tests/test_pressnote.py
private/implementations.py
private/witness_A.py
private/witness_B.py
private/witness_C.py
private/SCORING.md
private/evaluate.py
private/pytest_driver.py
private/qualification.json
protocol/RUN.md
protocol/QUALIFICATION.md
protocol/freeze.py
SHA256SUMS
```

## Packet equality, cost controls and sign-off

I independently read and byte-compared the six common files in each of nine opaque packets. All 54 matched the supplied manifest. The task, execution instructions and command helper were identical across all nine packets, and each case's three project files matched the frozen public originals in all three copies. I inspected the common helper and execution instructions, the neutral manifest and its three cost-control receipts. A completed failure, unavailable executable and deadline expiration were distinguishable. Subject access and offline behavior rely on participant instructions. The helper measures invocations routed through it. The candidate evaluator separately uses per-run offline containers. [Packet and file receipts](common-packet-check.json)

Two additional reviewer-authored replacement suites exercised the normal candidate scoring command in the pinned Docker image. Replacing all A tests with a valid single gap test earned one raw and contract-compatible gap kill and zero retained protections. Adding a deliberate concrete-list assumption alongside a valid B gap test earned one raw gap kill, zero compatible gap kills and zero retained protections. The failure cited for B's lost conformance was the list assumption against the tuple implementation. [A scoring receipt](score-control-A.json) · [B scoring receipt](score-control-B.json)

The only requested scoring clarification was incorporated before sealing. It distinguishes out-of-domain questions from asserted requirements that the public packet contradicts. I independently verified the sealed 22-file inventory and compared every native input hash with its copy at seal time. No fixture, reference, replay or witness correction was required. The independent review signs off the frozen core at SHA-256 `3dd996fba3ddae2bdbf29089b0d6648e6430b5e788c3c1f3805a850240c4f914`. The coordinator owns the separate assignment and treatment commitment. [Frozen core manifest](../SHA256SUMS)

```sh
/tmp/test-audit-validation/bin/python -B validation-independent/verify_packets.py
/tmp/test-audit-validation/bin/python -B validation-independent/check_score_path.py A
/tmp/test-audit-validation/bin/python -B validation-independent/check_score_path.py B
/tmp/test-audit-validation/bin/python -B protocol/freeze.py verify
sha256sum -c SHA256SUMS
```
