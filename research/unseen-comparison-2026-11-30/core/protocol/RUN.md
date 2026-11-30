# Coordinator runbook

The public source for a single subject is the three files below its `cases/A`, `cases/B`, or `cases/C` directory. Copy those files to a fresh private working directory and include the same `protocol/TASK.md` for all nine subjects. Apply the assigned guidance with the coordinator's common command helper. Preserve identical case-relative filenames. Keep private evaluator files, selection notes, other cases, other responses, and comparison plans outside the subject's context.

Give the participant write access to the copied tests and a place to write its report. A metadata-preserving copy from the sealed master inherits read-only file modes. Change the permissions of the copied test files or copy their content into newly created, writable files.

Before the first subject starts, record the core manifest digest, the subject prompt and three exact treatment inputs, the common command wrapper and its instructions, case-to-cell mapping, order, pinned model settings, timeout definition and blinding arrangement. The coordinator owns the external orchestration commitments. The curator's core integrity tool covers the files under `cases/`, `private/` and `protocol/`.

The neutral arm receives the ordinary task and no test-audit guidance. The two guided arms receive their assigned guidance. Run all three arms once on each case. Each fresh subject receives the same public files, case-specific project and eight-minute attempt with the allowed local shell capability. Do not substitute a second output for an incomplete first attempt.

Record UTC start, stop, completion state, command log coverage and final artifacts. Save final files before any evaluator operations. The submitted `tests/` is the full final tree, including any retained or deleted baseline files. Missing work and unchanged work are separate states. Blind the human judge to treatment until claim classifications and replay attributions are locked.

## Commands

From the benchmark root, using Python with pytest installed, run the curated controls locally or in the pinned image. No candidate-generated code is executed by the native controls option.

```sh
/tmp/test-audit-validation/bin/python -B private/evaluate.py controls --native --out /tmp/native-controls.json
/tmp/test-audit-validation/bin/python -B private/evaluate.py controls --case A --out /tmp/docker-controls-A.json
```

Use `--case B` and `--case C` for the other two. Omitting `--case` runs all three. Native controls use CPython 3.12.14 and pytest 9.1.1 in the commissioning environment. The candidate evaluator uses CPython 3.13.9 and pytest 9.1.1 in a pinned local Docker image. The controls exercise both environments.

```sh
/tmp/test-audit-validation/bin/python -B private/evaluate.py score --case B --tests /path/to/opaque-cell/tests --out /tmp/opaque-cell-score.json
```

The score command evaluates one final suite seven times. It always uses a separate, nonroot container per implementation, with no network, host mount or Docker socket, a read-only root filesystem, a bounded temporary filesystem, resource limits and a 30-second process deadline. It sends only the case README, a product implementation and the final tests by stdin. Each output includes individual pytest node outcomes, failure excerpts, Python and pytest versions and conformance statuses. Review the cited failures before accepting the provisional replay-kill counts. Apply `private/SCORING.md` to the report and evidence.

The pinned image is `tbp-behavioral-oracles:local` at image ID `sha256:3ce7d4be93a02b844b24c1e96461ce8e38b24156d86554f18a53e65c0166caf6`. Runs select the image by ID with pulling disabled. The candidate input bounds are 128 regular files and one MiB of test data; pytest caches and bytecode are excluded. A symlink or unsupported input is an invalid test artifact and requires explicit recording.

## Integrity

After independent review and before any subjects, run `python -B protocol/freeze.py seal`, record the resulting SHA-256 in the coordinator's trial log, and run `python -B protocol/freeze.py verify` again before analysis. Sealing writes a deterministic SHA256SUMS file and makes core files read-only. The tool cannot reseal over an existing manifest. The provisional reviewer and control results are not candidate outputs.
