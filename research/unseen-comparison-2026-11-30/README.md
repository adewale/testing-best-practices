# Fresh frozen comparison, November 30, 2026

Read [results and limits](RESULTS.md) and the [content comparison](CONTENT-COMPARISON.md).
The study compared our **0.3.5**, OpenClaw Test Audit and no guidance. All arms
repaired the six sampled target gaps and retained the six sampled protections.
It does not establish an advantage for our skill, or measure the subsequent
0.3.6 repairs.

This packet contains only newly authored synthetic projects and public skill
sources. `core/private/` was hidden from subjects during the study; its scoring
key and faulty implementations are now public. It contains no private portfolio
repository source or findings.

- `core/` retains the frozen cases, selection protocol, scoring rule, evaluator,
  qualification and independent pre-run probes. The original 22-file core
  manifest is unchanged. `core/runtime/` records the Docker build inputs from
  the compared revision separately from that manifest.
- `guidance/` has one copy of each exact supplied treatment, with original
  references and the OpenClaw license. `FREEZE.json` records each subject's
  original packet hashes. Common files and placement are also documented in
  `neutral-packet-manifest.json`.
- `submissions/` retains all nine reports and final test trees. Each
  `command-receipts.tar.gz` holds the original command JSON, stdout and stderr
  bytes, rather than duplicating hundreds of log files in Git's file list.
  `execution.json` records every uncompressed artifact hash and observed timing;
  `command-archives.json` identifies the compressed archives.
- `evaluation/` contains every original native verifier result and process
  receipt. `blind-review/` preserves exactly what the two blind reviewers saw.
- `judges/` contains both separately hashed reviews and the lossless-numeric
  clarification. The disclosed counting disagreement is preserved.
  `BLIND-RECONCILIATION.md` was written before the treatment key was opened.
- `aggregate.py` derives costs directly from command archives and joins the
  sealed findings and replay results. `RESULTS.json` and `costs.json` are derived
  summaries, not substitute source observations.

Verify the frozen evidence without executing candidate code or extracting logs:

```sh
python3 verify-evidence.py
```

Recompute the summaries from this packet:

```sh
python3 aggregate.py
```

The candidate verifier in `core/private/evaluate.py` executes untrusted suites
only in bounded offline Docker. Its original immutable image ID and actual
Python/pytest versions are recorded. Re-execution requires that image to be
available. A new build from `core/runtime/` may have a different image ID; qualify
and label that as a new runtime analysis rather than replacing historical
results or claiming the original image was reproduced. The eight-minute model
attempts and their unavailable token/dollar telemetry cannot be reconstructed
from native pytest timings.

Now that these cases and controls are public, use them for regression calibration,
not as unseen cases in a future performance claim.
