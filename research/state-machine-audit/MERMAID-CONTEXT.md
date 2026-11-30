# Learning from the owner's Mermaid state audit

The owner supplied Everystate and the implicit-state-machine audit prompt. The resulting [Agentic Mermaid PR626](https://github.com/adewale/agentic-mermaid/pull/626), inspected at `db93a70772f858d09166f4363d67e3c7de341562`, explicitly attributes its work to that audit. These are existing findings from that work, not new discoveries credited to this portfolio review. PR626 was open at inspection; its stated test counts and payload measurements were not independently rerun here.

The PR describes five boundaries: late share decoding versus accepted editor changes; deferred section downloads versus newer navigation; exact JSON-RPC request/cancellation identity; invocation options and registered styles across lazy imports; and hosted execution deadlines through response-body consumption. Models supplied bounded schedules, followed by production-boundary regression tests. The PR explicitly separates those kinds of evidence.

Three production files were opened at the pinned head through the GitHub connector:

| File | Git blob | Source observation |
|---|---|---|
| [render-options-snapshot.ts](https://github.com/adewale/agentic-mermaid/blob/db93a70772f858d09166f4363d67e3c7de341562/src/render-options-snapshot.ts) | `ca85e9fe658969ec859bdb4a395945b6c4e715f9` | Capture caller data and callback identity before the first await. Named styles have an explicit capture boundary; full schema validation remains deferred under its canonical owner. |
| [mcp/protocol.ts](https://github.com/adewale/agentic-mermaid/blob/db93a70772f858d09166f4363d67e3c7de341562/src/mcp/protocol.ts) | `c7a573e509517494a5418dda40b21dfd2cf4e191` | Preserve unsafe numeric request identities before ordinary JSON parsing; normalize decimal identity separately from temporary sentinels, string IDs and wire spelling. Cancellation is another identity consumer. |
| [execute-loader.ts](https://github.com/adewale/agentic-mermaid/blob/db93a70772f858d09166f4363d67e3c7de341562/website/src/execute-loader.ts) | `54a63238b84c6992c2c8e1e7efbb1df4a8e4b1e4` | A shared deadline encloses headers and body. Cleanup does not await a stalled cancellation promise. A body error is caught after execution so it cannot trigger the startup-syntax retry. |

These examples improve the audit questions beyond a list of flags: who owns this completion, what does this identity mean, what was captured at invocation, and when is an operation actually finished? A lifecycle should include consumption and recovery as well as initiation.

They also show why construction and independent protection coexist. An owned options snapshot preserves invocation meaning; it does not replace canonical schema validation or the external runtime deadline. Exact identity still needs a codec at the wire boundary. Removing redundant internal checks requires a demonstrated owner, while external failures retain their own controls.

The new state-map checker originally rounded distinct nanosecond decimal observations to the same float in a frozen candidate. Its final reader refuses numeric literals that cannot round-trip and compares admitted numeric facts through their decimal meaning. Integer nanoseconds preserve a one-unit difference. This is a concrete instrument repair, not evidence that the checker verifies arbitrary source code or that all PR626 schedules have been replayed here.
