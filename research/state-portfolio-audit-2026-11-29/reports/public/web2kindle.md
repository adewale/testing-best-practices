# web2kindle completes a workflow after the mail provider refuses its request

Reviewed `adewale/web2kindle` at `1ffc9e48b3620ec3ef7d50169842369fdeec61c8`. The scope was the web form, the `POST /send` handler, the cached-article workflow and the provider response. The extension’s corresponding submit handler was also read. The product describes sending a formatted document to the supplied Kindle email. [README.md lines 40–45](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/README.md#L40-L45)

## State and transition authority

| Transition | Owner and observation |
| --- | --- |
| Submitted → rejected or queued | The Worker parses the URL and email. It returns HTTP 400 for an invalid value. For a valid request it creates a workflow and returns its ID and current status. The HTTP 200 is an acknowledgment of submission. [src/index.ts lines 13–39](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/index.ts#L13-L39) |
| Queued → attachment available | The workflow tests for an exact key in a prefix-based listing. On a miss, the browser controller stores rendered bytes with a seven-day expiry. The send step subsequently reads the bytes from KV. Exact key matching protects article identity. [src/workflow.ts lines 12–27](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/workflow.ts#L12-L27) · [src/browser.ts lines 33–46](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/browser.ts#L33-L46) |
| Attachment available → accepted or refused | Resend supplies the outcome of the email request. The send helper forwards it. The workflow stores the result of the send step in a local variable and then returns. Kindle receipt lies beyond this acceptance boundary. [src/email.ts lines 4–17](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/email.ts#L4-L17) · [src/workflow.ts lines 25–29](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/workflow.ts#L25-L29) |
| Form submitted → processing → feedback | Each submission starts a request and timer. Every callback writes to the same message element, regardless of which submission currently occupies the form. [public/index.html lines 252–290](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/index.html#L252-L290) |

## Witnessed · A provider refusal reaches terminal `complete`

The local Worker accepted a valid request for a cached article. The isolated mail endpoint saw one attempt and returned HTTP 429 to the real Resend SDK. The workflow engine recorded a send-step result containing `data: null` and `error.name: "rate_limit_exceeded"`, then reported the instance as `complete`. In the control, the endpoint returned HTTP 200 with a message ID. That instance also reached `complete`. [src/workflow.ts lines 25–29](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/workflow.ts#L25-L29) · [package-lock.json lines 2334–2341](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/package-lock.json#L2334-L2341)

Make the send step produce an accepted message ID only after the provider confirms it. A rate limit should take the workflow’s retryable error path. A permanent refusal should yield a terminal failure. Keep the Worker’s input validation and distinguish queue acceptance in the UI from the later provider result.

## Witnessed · An older success overwrites the newer form rejection

Chromium submitted `accepted@example.invalid`, then `reader@local`. The browser accepted the second address’s syntax and the real Worker rejected it with HTTP 400. The form correctly showed “Could not send article to your Kindle”. Releasing the older request’s HTTP 200 then changed that message to “Article is being sent to your Kindle!” while the form still displayed `reader@local`. Submitting `reader@local` alone showed the failure message. The backend made the intended decisions for each address. The visible feedback lost the association. [public/index.html lines 111–130](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/index.html#L111-L130) · [public/index.html lines 265–284](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/index.html#L265-L284) · [src/index.ts lines 13–29](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/src/index.ts#L13-L29)

Give each submission an identity. Have the current submission own writes to the shared message, including the timer that hides it. Both requests can still run. The extension contains the same completion and timer pattern. Its runtime was outside this replay. [public/index.html lines 287–290](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/index.html#L287-L290) · [public/extension.js lines 38–63](https://github.com/adewale/web2kindle/blob/1ffc9e48b3620ec3ef7d50169842369fdeec61c8/public/extension.js#L38-L63)

## Checks and limits

From the audit directory, the following replay checked the pinned inputs, ran `tsc --noEmit`, built with Wrangler’s `deploy --dry-run`, and verified both behaviors and their controls. Two runs exited 0 and produced the same four recorded observations.

```sh
node evidence/public/web2kindle/replay.cjs sources/web2kindle \
  /tmp/web2kindle-assessment-7mty_s85/node_modules \
  /tmp/atlas-assessment-hfe7tg/node_modules/playwright-core
```

Workerd and Miniflare ran the production bundle, workflow and local KV. The harness added a read-only route to query workflow status and preloaded synthetic attachment bytes. All outbound mail requests ended in an in-process HTTP responder. Chromium loaded the pinned form with local HTTP interception, including the controlled delay on its older response. The replay used the dependencies already installed for this lockfile and Chromium 156. Cloud services, PDF rendering, email transport beyond the SDK, Kindle delivery and the extension runtime were untested. [Replay](../../evidence/public/web2kindle/replay.cjs) · [Form driver](../../evidence/public/web2kindle/form.cjs) · [Observed results](../../evidence/public/web2kindle/observed.jsonl)

<!-- audit-record
{"revision":"1ffc9e48b3620ec3ef7d50169842369fdeec61c8","read":["README.md","src/index.ts","src/workflow.ts","src/email.ts","src/browser.ts","public/index.html","public/extension.html","public/extension.js","wrangler.json","package.json","package-lock.json","tsconfig.json","worker-configuration.d.ts","src/types.d.ts"],"executions":["tsc --noEmit and wrangler deploy --dry-run against a scratch copy of the pinned project with the locked dependencies, exit 0","node evidence/public/web2kindle/replay.cjs, locked workerd/Miniflare plus Resend and local HTTP 200/429, both instances complete, exit 0","Same replay, Chromium web form against local Worker, sequential rejection control and reverse completion of HTTP 200/400, exit 0"],"findings":[{"class":"witnessed","title":"Workflow completes after the provider refuses the email request"},{"class":"witnessed","title":"An older successful submission overwrites a newer form rejection"}]}
-->
