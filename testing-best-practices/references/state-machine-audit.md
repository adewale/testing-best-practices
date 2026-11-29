# Audit an implicit state machine

Find implicit state machines in this codebase. Map their states and transitions, and flag any invalid states, races, or lost updates.

Start with one observable promise and a source revision. For example, publishing a completed run must preserve every observation that contributed to its verdict. Follow the public writer, reader and storage path. Status flags, nullable payloads, retry loops, caches, background completions and repair code are leads. A count of leads has no bearing on reachability.

## Build the map from the owner

1. Name the state needed to predict the next action. Include the value, who owns it, and relevant identity, revision, bounds, pending work or history. Check initialization, deserialization of older rows, retry, cancellation and restart as applicable.
2. Write a row for each material transition. Record the prior state, event and actor, guard, reads, writes or side effects, successor, and source function. Split reads from writes across queues, awaits or transaction boundaries. Treat calls to user callbacks and event listeners as potential re-entry points: schedule a legal nested action and verify that the returning frame still owns any terminal effect. Call an action atomic only when the actual lock, transaction, conditional write or event-loop segment supplies that guarantee; synchronous re-entry can split that segment.
3. Write an invariant another observer could check. Try a legal sequence and a sequence that could break it. For a lost update, order two reads of revision 0, commit writer A, then resume writer B with its stale value. For a race, give the timing condition and both possible outcomes. Separate a safety violation from a delay. A progress claim needs explicit scheduling and failure assumptions.
4. Replay the shortest useful sequence through the real owner using controlled completions, a barrier, a temporary store or a captured trace. Check order, expected and actual values, and the source responsible. Distinguish a reproduced bug, a reachable state in a bounded model, and an unknown path. When the behavior is unspecified, describe what the code did and the contract decision still needed.

A race detector can stay green when separately synchronized writes use a stale read. A deterministic interleaving can still expose a lost update by asserting the final value against the accepted operations.

| Audit question | Concrete witness | Candidate structural repair |
|---|---|---|
| Can a caller change something the value already certified? | Construct from a mutable list, then clear the original and read the result. For nested data, mutate a field used by the invariant. | Take an owned snapshot at construction, deep enough for the actual promise, or transfer exclusive ownership. |
| Which combinations of verdict, score and evidence are legal? | A judge exits nonzero after writing valid JSON. A real completed check can also legitimately fail. | Put the required payload on each validated variant, such as completed(pass/fail) and unavailable(reason). Derive display and exit status from the variant. Parse persisted results on entry. |
| Does the search key preserve every fact that can change future routes? | Reach one location twice with different incoming directions or remaining budgets. Check whether both arrivals have the same legal and optimal continuations. | Include the deciding context in the search state or establish a valid dominance rule before pruning. |
| What exactly was certified at capture? | Keep bytes fixed while changing source identity, configuration or certification status. Record two observations with the same path but different results. Check what the receiver gets. | Capture the relevant provenance and certification envelope with the data. Retain every observation required by the contract, including duplicates or their multiplicity, before deriving a summary. |
| Which invocation owns an asynchronous completion? | Start A, accept an edit or start B, then complete or fail A. Also mutate options after calling an entry point but before its lazy import completes. | Give accepted work a generation and an owned invocation snapshot. Commit only while that generation still owns the destination; independent downloads may remain reusable. |
| Is identity preserved through parsing, queuing and cancellation? | Use adjacent large numeric IDs, equivalent decimal/exponent values, and a string that spells the same number. Cancel one request and observe which work stops. | Parse identity without lossy conversion and carry it through every consumer. Distinguish logical identity from display or wire spelling. Test allowed equivalent representations as well as collisions. |
| Which phases does a deadline cover? | Return headers, stall the body, then make cleanup stall. Inject a decode error after the operation has executed. | Own one deadline across the response lifecycle. Separate startup refusal from a failed result read so recovery cannot execute a completed action twice; bounded cleanup must not delay the caller indefinitely. |
| Can an empty or unresolved selection reach a successful caller? | Exercise explicit empty, mixed valid/unknown, and omitted/default requests. Assert the enrolled identities and the invocation count from an independent inventory. | Parse the request into owned, known, nonempty selections or the specified explicit empty/error variant. Keep defaults and intentional empty cases distinct when their semantics differ. |
| Which session owns queued work and the visible state? | Enqueue under A, start switching to B, and fail B's initial load. Then let A's work complete. Record the active ID, visible data and destination of the queued effect. | Bind queued work to its originating session. Stage a candidate until activation can publish its ID and loaded data together. Handle stale completions at that owner. |
| Can recovery find an unfinished side effect? | Persist “done,” fail the first output write, and restart. Inspect the durable output and the recovery query. | Commit related rows atomically when possible. For an external effect, persist a pending intent or outbox record and settle it after acknowledgment, with retry and deduplication appropriate to that boundary. |
| Do two systems independently control a membership claim? | Local enrollment succeeds and remote registration fails, or the remote service evicts an entry later. Observe what the UI reports. | Represent local and remote observations separately. Expose pending or unknown remote state and reconcile against the service that owns membership. |
| Can a display name collide or a derived link outlive its match? | Give distinct sources the same title, path alias or timestamp, then clear one match. Inspect both stored records and their displayed links. | Allocate identity and storage path atomically from stable source or run identity. Derive the link and its payload from the same optional match so clearing it clears both. |

Ask where repeated defensive checks compensate for loose internal representation. Keep controls against independent failures, including untrusted ingress, storage drift, authorization, external outages, recovery and artifact loss. Collapse a guard only when all supported paths go through the invariant owner and a keeper catches the same fault.

## Follow publication, recovery and composition

The next transition often exposes a defect that an isolated successful call hides. Include the reader and the next operation in the witness.

- **Operation identity and cleanup.** Let writer A commit, start writer B, then resume A's cleanup. A may retire only its own files. Repeat with identical payloads: a content hash cannot identify which transaction committed. Keep content hashes for integrity and use a separate operation identity for ownership.
- **Publishing a generation.** Pause a writer between replacing several output paths and let an ordinary reader run. A rollback handler cannot run after process termination. Prefer immutable prepared generations selected by one atomic reference; resolve that reference once per read. Atomic publication prevents partial visibility; it does not prevent two writers from deriving replacements from the same old value. A read–modify–write needs a transaction, conditional revision update or an owner that serializes the whole transition. Retain independent write, close, corruption and recovery checks.
- **Composing queued commands.** Queue two different creates to one HTTP endpoint, or two assignments to different fields of one entity. A later action supersedes an earlier one only under the operation's actual merge law. Construct the complete command before selecting online or offline transport, so a fallback cannot omit an option.
- **Owning the whole operation.** Let a pipeline enqueue its next stage while a workflow is waiting for started work. A snapshot of individual promises can settle before the pipeline does. Register the enclosing operation for its whole lifetime and close progress publication only after owned work settles. Queue a second operation behind a budget-consuming first operation: dispatch must decide against the current balance when the slot is acquired. Keep separate accounting for work already running; admission estimates do not establish exact provider costs.
- **Absence and projections.** Publish optional data, then publish a generation where it is absent. Its owned output paths and links must follow that absence decision. An omitted write is different from an intended removal. Rebuild derived labels and references from the same authored state after a supported edit.
- **Terminal and retryable states.** Close a transport, then submit another call. Fail initialization, restore the service, then make a fresh explicit request. Distinguish idle from closed, an in-flight promise from a cached rejection, and a manual pause from a recoverable failure suspension. The actor that stopped work determines who may resume it.
- **Unavailable, absent and valid empty.** A failed fetch cannot establish that a document is absent. A completed empty collection may be valid and have no median. Model these outcomes separately instead of substituting an empty string or rejecting all empty results.
- **Context carried by a parser.** Nest a code fence or quotation and then close it. The parser needs the opening delimiter and inherited quote/proposal role to interpret the next token. Flattening the context first makes a later filter unable to recover it.
- **One rule, several consumers.** If local and CI validators disagree about a legitimate file or registry entry, identify the authoritative package policy or schema. Have consumers use that owner instead of adding another copied whitelist. Keep semantic checks that the schema does not express, such as fixture ownership or supported workflow coverage.

## Check a small explicit graph

The optional Python 3 helper walks a supplied finite graph and returns a shortest declared transition path to each reachable invariant violation. It can also check separately recorded, ordered observations. The author chooses the graph, properties and scope. A source field is a pointer supplied by the author. Inspect that source and reproduce a witness before assigning an implementation bug. [check-state-map.py](../scripts/check-state-map.py)

This toy receipt emits two observations about the same path. The map describes a collector that retains both. Save it as `map.json`.

```json
{
  "machine": "receipt",
  "scope": "One collector, a two-observation run, one publication. Crash and restart omitted.",
  "initial": ["collecting"],
  "states": {
    "collecting": {"phase": "open"},
    "published": {"phase": "final", "seen": ["p:ok", "p:failed"], "kept": ["p:ok", "p:failed"]}
  },
  "transitions": [
    {"from": "collecting", "action": "publish", "to": "published", "source": "example collector.publish"}
  ],
  "invariants": {
    "PreserveObservations": {"when": {"phase": "final"}, "require": {"kept": {"field": "seen"}}}
  }
}
```

An implementation that overwrites the first observation can produce this trace. Save it as `run.json`. The input and published output must come from separate observation points. Re-reading the published summary to populate both fields would hide the loss.

```json
{
  "source": "illustrative collector input and published receipt",
  "steps": [
    {"state": "collecting", "facts": {"phase": "open"}},
    {"action": "publish", "state": "published", "facts": {
      "phase": "final", "seen": ["p:ok", "p:failed"], "kept": ["p:failed"]
    }}
  ]
}
```

Run from the installed skill directory.

```sh
python3 scripts/check-state-map.py map.json --trace run.json
```

The model alone exits 0. Including this trace exits 1 and reports both an invariant violation and a disagreement with the declared `published` state at step 2. Removing `kept` from that observation makes the invariant unknown and exits 3. An explicit empty array supplies an observed value.

- `initial` lists the possible starting IDs. `states` maps IDs to named JSON facts. `transitions` identifies an action, endpoints and source for each edge. All declared edges can be traversed. Encode a guard by splitting states if it affects the successor. Only the reachable subgraph enters the model verdict. Absent edges outside the supplied graph remain unexamined.
- Each named invariant has an optional equality-based `when` guard and a nonempty `require`. A requirement compares with a literal JSON value or with another fact using `{"field":"name"}`. Array order and multiplicity count. Numeric literals that would lose precision during JSON roundtrip are rejected as invalid input. Use exact integer units or strings for high-precision timestamps and identifiers; the helper does not approximate them. Facts may be omitted. An unknown guard, missing deciding fact, or guard never seen true prevents a complete result for that invariant. State labels alone supply no observed facts.
- Repeat `--trace` for independent recordings. Each trace starts with its initial state and records every subsequent action in order. Logged facts that disagree with declared values are mismatches. Unlogged facts outside the tested invariants remain unconstrained. An unfamiliar observed state is reported as unmapped. Missing instrumentation, an incomplete model or a real source bug can explain a mismatch.
- Exit 0 means the entered reachable states and provided observations satisfied the entered checks. Exit 1 carries a witness against the map or invariant. Exit 2 identifies malformed input. Exit 3 means evidence is incomplete. Findings and supplied valid traces are retained even when another input determines the exit code. The helper implements finite graph traversal and safety predicates. Interleaving generation, timing and liveness need another model or test.

## When interleavings need a model checker

Everystate can explore a small finite TLA+ specification. Give each independently interleavable source operation an action, bound the workers and retries, and check an invariant. Record fairness assumptions for liveness. Run a known-broken configuration and its repaired counterpart. Inspect each counterexample against the source and replay it through an independently observed entry point. [Everystate workflow at the inspected revision](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/skills/formal-verification/SKILL.md)

Everystate's `conform` compares one ordered recording with the model. Missing variables are unconstrained. `-hidden` admits unlogged steps and `-stutter` admits repeated snapshots, so justify their use against the recorder. A limit or malformed trace gives no verdict. Random simulation covers the generated behaviors. The upstream checker stores states in memory, documents compatibility differences from TLC and skips TLAPS proofs. [Trace implementation](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/src/conform.rs) · [Conformance report](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/CONFORMANCE.md) · [Engine limits](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/README.md#not-supported)

For each project, report the revision, owners inspected, actual commands and outcomes, scope omitted, or reason runtime evidence was unavailable. Give a concrete source trace or label a bounded model witness as such. If an independent boundary still needs its own check, identify the failure it guards.

Compare findings with available earlier audits by mechanism and source revision. A repeated witness verifies reachability in that snapshot; an unmatched finding has no established first-discovery claim. Record when worked examples, earlier findings or evolving guidance directed the review. Guided repair verification and discovery under independent frozen conditions answer different questions.

The owner-requested Agentic Mermaid audit in [PR626](https://github.com/adewale/agentic-mermaid/pull/626) provides concrete examples of these schedules. Its bounded models motivated production regression tests; the PR does not claim a whole-codebase proof.
