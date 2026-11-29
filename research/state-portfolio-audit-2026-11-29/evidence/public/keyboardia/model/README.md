# Session ownership during reconnect

Keyboardia buffers server-bound edits while the socket is connecting. A new session also opens a socket and receives a snapshot. The queue belongs to the multiplayer connection object across both operations. This model asks whether a queued edit can be sent on a socket for a different session. [Enqueue](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/sync/multiplayer.ts#L587-L627) · [Switch](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/hooks/useMultiplayer.ts#L100-L119) · [Snapshot replay](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/sync/multiplayer.ts#L1616-L1620)

The model has two editable sessions and one queue slot. A dropped socket can reconnect to the same session or be replaced by the other session. The probe creates a single identifiable edit in A and records the socket URL, queue depth, and replayed message. Its labels name observed API steps. The origin label comes from test input and the destination comes from the URL of the socket that received the message. The model omits queue expiry, multiple edits, transport internals, the server, and browser scheduling. The proposed configuration discards a pending edit when its session is left. Preserving separate per-session queues would be another policy that requires its own model.

| Check | Observed result |
|---|---|
| Current queue ownership | The invariant fails at depth 5. |
| Proposed session-owned queue | All 22 reachable model states satisfy the invariant. |
| Current behavior against both code traces | Both five-observation traces conform. |
| Proposed behavior against normal reconnect | All five observations conform. |
| Proposed behavior against a session switch | At step 4 the replacement socket is for B, with A’s edit still pending. The model expects an empty queue. |

Use Everystate revision `875466de890971dd8596a7f58dc078214661d92b` to reproduce the engine results. With the directory containing a checkout of that revision supplied as the argument, run `python replay.py /path/to/everystate`. The two JSONL files are included. To record them again, use Node 24 with the production inputs from the adjacent manifest and run `SESSION_QUEUE_RECORD_TRACE=1 node --disable-warning=ExperimentalWarning --experimental-transform-types ../probe.mjs` from this directory. The probe supplies in-memory sockets, HTTP responses, and browser history. The check observed a wrong-destination client message. It did not run a server or a modified product. [Model](SessionQueue.tla) · [Normal reconnect trace](observed-A.jsonl) · [Session-switch trace](observed-B.jsonl) · [Machine output](results.json) · [Pinned Everystate](https://github.com/mattzcarey/everystate/tree/875466de890971dd8596a7f58dc078214661d92b)
