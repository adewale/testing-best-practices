# A reader can observe a missing answer during a successful rerun

A completed result and its replacement both pass the artifact verifier before publication begins. The writer renames the previous directory to a backup, renames the staged replacement to the public location, and removes the backup. The grade and report commands look up the public location. The two filesystem renames are separate operations. [Publisher](https://github.com/adewale/skill-eval-harness/blob/64bc5b2bbc59e439b403bfc1c25af567783a7c82/skill_benchmark.py#L8765-L8782)

Two barriers in the local probe determine when the writer advances past the first rename. Each rename still runs on the real filesystem. The reader uses fresh production grade, benchmark and JUnit CLI processes. Both generations and their real commit markers remain on disk. The writer finishes successfully in both schedules. The deployment environment and additional simultaneous writers are outside this check.

| Schedule | Before publication | Between renames | After publication |
|---|---|---|---|
| Reader enters the gap | Passing answer | Missing output in JUnit | Passing answer |
| Reader stays outside the gap | Passing answer | No read | Passing answer |

The finite TLA+ model covers one prepared replacement and one independent reader. The invariant asks whether a reader can observe a missing previously committed output. Everystate found a counterexample at depth 3 under the current two-step rule. Selecting a prepared generation atomically satisfied the predicate for all five reachable states in the proposed model. This design claim assumes the selected generation is already complete. The current model matched all six observations from the interleaved run. The atomic model rejected its intermediate missing state. Both models matched the four observed control steps. The current model permits one unlogged internal rename in the control because the reader was deliberately absent at that step. [Model](RunPublication.tla) · [Interleaved observations](observed.jsonl) · [Control](observed-outside-window.jsonl) · [Engine outputs and exact arguments](results.json)

From the pinned repository with its Python dependencies available, run `python -B /path/to/reader_window.py /path/to/observed.jsonl`. Append `--outside-only` for the control. The two production runs had writer exit 0. Each model command uses Node and the pinned engine’s `wasm/cli.mjs` followed by the arguments in the JSON results. [Reader probe](../reader_window.py) · [Reader results](reader-results.json) · [Control results](outside-reader-results.json) · [Pinned Everystate](https://github.com/mattzcarey/everystate/tree/875466de890971dd8596a7f58dc078214661d92b)
