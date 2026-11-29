# A reachable state in the published NonEmptyList example

The separate [experimental graph checker](STATE-MAP.md) now lives in this research directory. It is excluded from the installed skill; replaying a witness through the real owner remains the primary audit artifact.

At testing-best-practices `a14d3531f5a501a22ba0999594056dad78249179`, the Python constructor accepted a caller-owned list. Clearing that list after construction emptied the frozen object's `items`. Reading its public `first` property then raised `IndexError`. The repaired constructor takes a tuple snapshot and checks that snapshot for emptiness. With the same operations, `first` returned the original item. [Published example](../../testing-best-practices/references/correctness-by-construction.md#python-collection-ownership)

## Source operations and bounds

| Model action | Observed Python operation | State that can change |
|---|---|---|
| Initial | Caller creates `source = ["one"]` in the recorded run | Input length |
| `Construct` | `value = NonEmptyList(source)` | Instance available or construction rejected, length of held collection |
| `ClearSource` | `source.clear()` | Input length, and held length only when the object borrowed the list |
| `ReadFirst` | `value.first` | Return value or observed `IndexError` |

The finite model includes initial lengths zero and one, one caller, at most one clear and one read. It permits a clear before or after construction or reading. Both configurations check `TypeOK` and the safety invariant `FirstIsTotal`. Finite completed sequences can stop, so deadlock checking is disabled. Element mutation, hostile reflection, concurrency inside a constructor, and eventual progress are outside the experiment. A tuple preserves membership even when an element itself remains mutable. [Model](NonEmpty.tla) · [Owned configuration](NonEmpty.cfg) · [Borrowed configuration](Borrowed.cfg)

## Observed results

| Input | Model | Exit | Result |
|---|---|---:|---|
| Finite search | Borrowed | 12 | `FirstIsTotal` failed after Construct → ClearSource → ReadFirst. The search had found 7 distinct states when it stopped. |
| Finite search | Owned | 0 | 9 generated, 7 distinct, queue empty. |
| Four observations from the baseline Python example | Borrowed | 12 | The trace reached the forbidden `index-error` result at observation 4. |
| Same baseline observations | Owned | 20 | At observation 3, held length was 0 and the model expected 1. |
| Four observations from the repaired Python example | Owned | 0 | All four matched. |
| Same repaired observations | Borrowed | 20 | At observation 3, held length was 1 and the model expected 0. |

The JSONL files were emitted by executing the class in each trusted Markdown source. The observer reads the caller list and the instance separately after each operation. The model counterexample matches the independently observed failure. The bounded search and the recordings say nothing about other Python classes or schedules. [Observer](observe_alias.py) · [Baseline trace](borrowed.jsonl) · [Repaired trace](owned.jsonl) · [Raw command results](results.json)

## Everystate revision and replay

The inspected upstream tree was `875466de890971dd8596a7f58dc078214661d92b`. It declares package version 0.4.1. The v0.4.1 release tag points at an earlier commit. These runs used the WASM artifact checked into the inspected tree, SHA-256 `d86c95423904d55a15d0a0e7f57a8c383e6c196edbbf28af90e85d4c0b5a1eb0`, with Node v24.22.3. The artifact was used as distributed. The normal skill and deterministic checks have no Everystate dependency. [Inspected upstream tree](https://github.com/mattzcarey/everystate/tree/875466de890971dd8596a7f58dc078214661d92b) · [Release tag](https://github.com/mattzcarey/everystate/releases/tag/v0.4.1)

The engine expands initialized states through successor actions, uses 64-bit state fingerprints, and evaluates configured invariants. Its separate conformance path matches ordered observations to candidate model states. An omitted variable leaves that part of the recording unconstrained. Hidden steps and stuttering change the matching assumptions. The upstream skill's charge example also ran as a control. Its owned idempotency configuration explored 29 states, disabling idempotency violated its charge invariant, and the supplied double-charge trace mismatched observation 5 in the correct configuration. Limiting candidates to one with three hidden steps returned exit 22 and no verdict. The published conformance comparison documents differences from TLC. [Checker](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/src/checker.rs) · [Trace matcher](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/src/conform.rs) · [Upstream example and bounds guidance](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/skills/formal-verification/SKILL.md) · [Compatibility](https://github.com/mattzcarey/everystate/blob/875466de890971dd8596a7f58dc078214661d92b/CONFORMANCE.md)

From this directory, with `EVERYSTATE_SRC` pointing to a checkout of that revision, run the model and observe its process exits.

```sh
node "$EVERYSTATE_SRC/wasm/cli.mjs" NonEmpty.tla
node "$EVERYSTATE_SRC/wasm/cli.mjs" -config Borrowed.cfg NonEmpty.tla
node "$EVERYSTATE_SRC/wasm/cli.mjs" conform -trace owned.jsonl NonEmpty.tla
node "$EVERYSTATE_SRC/wasm/cli.mjs" conform -trace borrowed.jsonl NonEmpty.tla
node "$EVERYSTATE_SRC/wasm/cli.mjs" conform -trace borrowed.jsonl -config Borrowed.cfg NonEmpty.tla
```

To reproduce the recordings, execute the examples from this repository. The baseline Git object must be available locally.

```sh
git show a14d3531f5a501a22ba0999594056dad78249179:testing-best-practices/references/correctness-by-construction.md | python3 observe_alias.py - | diff borrowed.jsonl -
python3 observe_alias.py ../../testing-best-practices/references/correctness-by-construction.md | diff owned.jsonl -
```
