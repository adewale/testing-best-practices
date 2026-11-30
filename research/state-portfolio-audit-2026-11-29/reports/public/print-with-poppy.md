# Print with Poppy can publish an expired checkout or retry one it has closed

**Repository** `adewale/print-with-poppy` at `3033f9b9425fe82e60484b877a9ac8c4b3107612`.

This review follows a single approved order from SQLite commit to its first checkout job and the customer's next read. The product defines a successful operation as a prepared checkout and assigns unresolved checkout creation to operator review after 24 hours. [SPEC.md L21–27](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/SPEC.md#L21-L27) · [README.md L151–156](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/README.md#L151-L156)

| Transition | Owner and observable result |
| --- | --- |
| A customer approves the current proposal. | `confirm` commits an `in_progress` operation, an `awaiting_payment` order and a pending checkout job together. The route then wakes the worker. A worker interruption after this commit can delay checkout without losing approval. [server/commerce.ts L245–273](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/commerce.ts#L245-L273) · [server/routes.ts L479–497](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/routes.ts#L479-L497) |
| A worker obtains a checkout. | The worker records its ID, URL and expiry and publishes a `succeeded` result. The demo payment handler independently checks expiry when the customer uses the link. [server/job-actions.ts L85–106](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts#L85-L106) · [server/routes.ts L346–369](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/routes.ts#L346-L369) |
| The first worker attempt finds an order more than 24 hours old with no checkout ID. | The worker records a failed operation and throws. Its caller passes that error to a separate retry policy. Cloudflare uses the same job and failure handlers. [server/job-actions.ts L71–85](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts#L71-L85) · [server/worker.ts L10–23](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/worker.ts#L10-L23) · [workers/commerce-state.ts L368–383](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/workers/commerce-state.ts#L368-L383) |

### Witnessed — A delayed demo checkout succeeds with an unusable payment link

The first worker run at 61 minutes published a checkout link that had expired 60 seconds earlier. The private order read already reported `checkoutExpired: true`. An immediate call to the demo payment handler threw `409 checkout_expired` and recorded no payment. With the same order inputs and first delivery at five minutes, the link had 3,300 seconds left and immediate simulated payment succeeded. The demo computes expiry from order creation, while the worker can publish success for up to 24 hours. The Stripe request also uses the original timestamp, but its outcome was outside this execution. [server/providers.ts L200–207](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/providers.ts#L200-L207) · [server/providers.ts L258–266](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/providers.ts#L258-L266) · [server/commerce.ts L340–347](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/commerce.ts#L340-L347)

Have the checkout worker validate the returned expiry at publication. If the permitted payment window has elapsed, settle the order with an expired result and a way to request a new quote. The payment handler still needs its own check because a valid link can expire after publication.

### Witnessed — A checkout closed for operator review stays in the retry queue

At 24 hours and one minute, the operation instructed the customer to request a new quote. The order still read `awaiting_payment` with no link, and the job remained `pending`. At the next due tick, the attempt count advanced from one to two with the same operator-review error. Every later attempt on this unchanged row takes the same age guard before reaching the provider. The order page maps the observed fields to “Preparing your checkout…”. The UI text was inspected in source. [server/job-actions.ts L73–85](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-actions.ts#L73-L85) · [server/job-failure.ts L7–42](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/server/job-failure.ts#L7-L42) · [src/main.tsx L942–956](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/src/main.tsx#L942-L956)

Let one transaction record the manual-review outcome on the job, order and operation. A parked job with the existing idempotency key gives an operator a record to reconcile, while the scheduler can reserve automatic retries for work that can still advance.

### Local checks

Node 24.22.3 ran each case with a fresh SQLite database, a generated 450 × 300 PNG, the product's demo session, upload, proposal, confirmation and worker, and the registered order-read and simulated-payment callbacks. The fixture advances the clock before the first worker invocation. It bypasses HTTP transport, middleware and dotenv loading. It uses the built-in demo providers and exercises neither a real outage nor deployed Cloudflare, Stripe, printer or email services. The repository suite was read selectively and was not run. Its expired-quote test covers expiry before approval. [tests/commerce.test.ts L303–332](https://github.com/adewale/print-with-poppy/blob/3033f9b9425fe82e60484b877a9ac8c4b3107612/tests/commerce.test.ts#L303-L332)

From the audit directory, use `control`, `late-link` or `terminal-retry` as the final argument. Their observed exit codes were 0, 1 and 1. The latter two assertions encode the expected checkout behavior. For a checkout with the repository dependencies already present, omit the module-base override and pass the checkout path. [Reproducer](../../evidence/public/print-with-poppy/checkout-deadlines.mjs) · [Recorded runs](../../evidence/public/print-with-poppy/observed.json)

```sh
POPPY_AUDIT_MODULE_BASE=working/print-with-poppy-deps \
  node --disable-warning=ExperimentalWarning --experimental-transform-types \
  evidence/public/print-with-poppy/checkout-deadlines.mjs sources/print-with-poppy late-link
```

<!-- audit-record
{"revision":"3033f9b9425fe82e60484b877a9ac8c4b3107612","read":["README.md","SPEC.md","package.json","server/commerce.ts","server/routes.ts","server/job-actions.ts","server/job-failure.ts","server/providers.ts","server/worker.ts","server/store-core.ts","server/store-schema.ts","server/types.ts","workers/commerce-state.ts","src/main.tsx","tests/commerce.test.ts"],"executions":["checkout-deadlines.mjs control: local Node demo, five-minute first delivery, payment accepted, exit 0","checkout-deadlines.mjs late-link: local Node demo, 61-minute first delivery, 409 checkout_expired on immediate use, exit 1","checkout-deadlines.mjs terminal-retry: local Node demo, first delivery at 24 h 1 min and another due tick, failed operation with pending job attempts 1 then 2, exit 1"],"findings":[{"class":"witnessed","title":"A delayed demo checkout succeeds with an unusable payment link"},{"class":"witnessed","title":"A checkout closed for operator review stays in the retry queue"}]}
-->
