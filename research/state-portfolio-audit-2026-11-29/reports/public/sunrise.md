# Sunrise loses a changed notification on a cache hit and credits queued work to the wrong scan

Reviewed `adewale/sunrise` on `main` at `360f413b742b7e95d2b856044cca49a9bcea8e32`. The scope was GitHub notification discovery, pagination, queue processing and the D1 rows read by the inbox and Runs page. Both manual refresh and scheduled discovery enter the same production scanner. [src/app.tsx lines 231–240](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx#L231-L240) · [src/index.ts lines 6–35](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/index.ts#L6-L35)

## Witnessed · A cached second page drops an update from the first page

A baseline scan returned two notification pages. The inbox contained **Original title**, dated May 10. On the next scan, page one returned HTTP 200 with **Updated title**, dated May 11, and page two returned HTTP 304. The scanner produced zero candidates. The next refresh sent the new first-page ETag and received a 304. The inbox still contained the May 10 title. With the same notification data and a fresh 200 response for page two, the new title appeared and survived the following refresh.

| Transition | Owner and effect |
| --- | --- |
| First page returns 200 | The pagination loop stores its ETag in D1 and holds its decoded records in memory. [src/scanner.ts lines 219–235](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L219-L235) |
| Second page returns 304 | The loop returns an empty array for the whole endpoint. The new first-page records never reach discovery, persistence or the queue. [src/scanner.ts lines 224–237](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L224-L237) · [src/scanner.ts lines 254–257](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L254-L257) · [src/scanner.ts lines 16–30](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L16-L30) |
| Owner opens the inbox | The dashboard loads the title and timestamp from the persisted action item. [src/app.tsx lines 337–346](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx#L337-L346) · [src/app.tsx lines 376–377](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx#L376-L377) |

A validator should identify a page whose records and continuation are recoverable. Persist those together, or fetch the page unconditionally when its representation is unavailable. A mixed result can publish records observed on fresh pages while withholding permission to infer a deletion until the full scope is known. The existing complete-scope check protects that deletion boundary. [src/scanner.ts lines 151–174](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L151-L174)

## Witnessed · A later scan takes credit for an earlier scan's queue delivery

Scan A enqueued one mention. Before its consumer ran, scan B saw the same mention plus another and enqueued both. All three messages were delivered once, in producer order. B reached **2 processed of 2** while its second subject was still pending. After the queue drained, A had **0 of 1** and B had **3 of 2**. In the control, delivering A's message before starting B left A at 1 of 1 and B at 2 of 2.

| Transition | Owner and effect |
| --- | --- |
| Each scan discovers a candidate | The producer puts its own run ID and the persisted change ID in the message. An existing change is shared by subject, endpoint and timestamp. Its row is reassigned to the newest run and marked pending again. [src/scanner.ts lines 85–105](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L85-L105) · [migrations/0001_initial.sql lines 4–5 and 15](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/migrations/0001_initial.sql#L4-L15) |
| Consumer handles A's message | It looks up the shared change by ID, classifies it, marks it processed, and increments the counter using the run ID it just read from that row. The worker acknowledges the successful return. [src/scanner.ts lines 110–122](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L110-L122) · [src/scanner.ts lines 132–149](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/scanner.ts#L132-L149) · [src/index.ts lines 29–35](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/index.ts#L29-L35) |
| Runs page reads progress | It displays both counters and treats processed greater than or equal to candidates as complete. The observed intermediate counts meet that condition with one subject still pending. [src/app.tsx lines 279–288](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx#L279-L288) · [src/app.tsx lines 301–309](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/src/app.tsx#L301-L309) · [app/pages/Runs.tsx line 9](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/app/pages/Runs.tsx#L9) |

Keep the shared change identity and give each `(run_id, change_id)` its own immutable work identity. Settle that work once as processed or ignored, and derive run progress from its settled work. This preserves independent queue retries and permits two runs to count their own observations exactly once. The project explicitly requires idempotent queue processing. [specs/sunrise-github-dashboard-spec.md lines 370–375](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/specs/sunrise-github-dashboard-spec.md#L370-L375)

## Local checks

The replay loaded the pinned TypeScript `runDiscovery` and `processGithubChange` under Node 24.22.3, applied all three repository migrations to in-memory SQLite, and executed the production SQL. A D1 adapter converted result shapes. A local HTTP fixture supplied GitHub responses, and a queue stub held the real producer's messages for delivery to the real consumer function. Each invocation began with an empty store. The Workers runtime, HTTP handlers, rendered UI, live services and full repository test suite were outside the execution scope. The checked-in round-trip test covers one discovery and delivery, and the checked-in cross-scan test processes messages inside `sendBatch`. [Replay script](../../evidence/public/sunrise/witness.mjs) · [Recorded commands and output](../../evidence/public/sunrise/observations.txt) · [test/queue-roundtrip.test.ts lines 35–68](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/queue-roundtrip.test.ts#L35-L68) · [test/scanner.test.ts lines 254–283](https://github.com/adewale/sunrise/blob/360f413b742b7e95d2b856044cca49a9bcea8e32/test/scanner.test.ts#L254-L283)

Run from `evidence/public/sunrise/` with `node --disable-warning=ExperimentalWarning witness.mjs` followed by the arguments below.

| Arguments | Observed exit | Assertion |
| --- | --- | --- |
| `pages full` | 0 | The changed first-page title reached the inbox. |
| `pages mixed` | 1 | The old title remained after the mixed response and the next refresh. |
| `queue timely` | 0 | Each run received credit for its own deliveries. |
| `queue delayed` | 1 | A lost one processed candidate and B gained one. |

<!-- audit-record
{"revision":"360f413b742b7e95d2b856044cca49a9bcea8e32","read":["README.md","src/index.ts","src/app.tsx","src/scanner.ts","src/classifier.ts","src/db.ts","src/types.ts","app/pages/Runs.tsx","migrations/0001_initial.sql","migrations/0002_inbox_indexes.sql","migrations/0003_remove_action_item_priority.sql","specs/sunrise-github-dashboard-spec.md","wrangler.jsonc","test/queue-roundtrip.test.ts","test/queue.test.ts","test/refresh.test.ts","test/scanner.test.ts"],"executions":["node --disable-warning=ExperimentalWarning witness.mjs pages full (exit 0)","node --disable-warning=ExperimentalWarning witness.mjs pages mixed (exit 1)","node --disable-warning=ExperimentalWarning witness.mjs queue timely (exit 0)","node --disable-warning=ExperimentalWarning witness.mjs queue delayed (exit 1)"],"findings":[{"class":"witnessed","title":"A cached second page drops an update from the first page"},{"class":"witnessed","title":"A later scan takes credit for an earlier scan's queue delivery"}]}
-->
