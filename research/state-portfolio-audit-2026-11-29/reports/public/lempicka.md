# Lempicka can show another upload’s result and lose a recent gallery entry

Reviewed `adewale/lempicka` at `d52cbffa061cc40247fc4cf18e4519fcd731cc19`. The scope covers the upload preview and the Worker’s recent-gallery publication. The app promises to show the original and generated image side by side and retain the ten latest generated URLs. [README.md:9–14](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/README.md#L9-L14)

## Witnessed — the preview and download can belong to an earlier upload

In Chromium, I chose A, then clicked the upload area and chose B while A was processing. B completed first. When A completed, the page still showed B as the original, but the result image and visible download link both pointed to A. The page reported “Transformation complete!” The same two files processed in sequence finished with B in all three places.

| Transition | What owns the visible state |
| --- | --- |
| Choose or drop a file → read its bytes → start a transform | Each file reader sets the shared original and hides the previous result. Starting the request disables the two buttons. The upload area still opens the file picker and still accepts drops. [src/index.html:550–559](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.html#L550-L559) · [src/index.html:660–694](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.html#L660-L694) |
| Request completes → publish result or error → enable controls | Each request writes the same result, status, download link and button state, regardless of which file now owns the original. [src/index.html:696–713](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.html#L696-L713) |

Give each accepted selection an identity before its file read begins. Keep its original and its pending or completed result together. Only the current selection may publish a read, result, error or button change. The response status and error checks still handle independent Worker failures.

## Witnessed — two successful transforms can leave only one gallery entry

Two requests posted different images to an empty local gallery. Each received HTTP 200 and its own output URL. After both responses, `GET /feed` returned only A. The serial control returned B followed by A. Neither entry was near expiry or the ten-image limit.

| Transition | What owns the durable state |
| --- | --- |
| Prediction succeeds → read current feed → prepend and trim → write feed | Each transform replaces the same KV value with its own edited copy. There is no shared append operation to preserve both contributions when their reads overlap. [src/index.js:113–151](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L113-L151) |
| Read feed → remove expired entries → publish images | The gallery route reads that one value and filters it by age. It has no other record of a displaced entry. [src/index.js:26–39](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L26-L39) · [src/index.js:191–205](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/src/index.js#L191-L205) |

Give one store authority over both append and read. For example, insert one row per successful prediction in a transaction and read the newest ten unexpired rows. Distinct completions then retain distinct rows. Expiry filtering and returning a successful image when storage is unavailable each serve separate purposes.

## Checks and bounds

Run these commands from the audit directory with the frozen checkout at `sources/lempicka`.

- `python evidence/public/lempicka/upload.py sources/lempicka` ran the exact HTML in Chromium 156.0.8078.79 with Playwright 1.62.0. Real file selection, file reads and DOM updates ran. All HTTP responses were local fixtures, with the two transform replies released in the stated order. [Browser witness](../../evidence/public/lempicka/upload.py)
- `node evidence/public/lempicka/gallery.mjs sources/lempicka` ran the actual Worker routes in workerd 1.20260518.1 with Miniflare 4.20260518.0 and a real, fresh local KV namespace per case. Only Replicate was stubbed. The two successful poll replies were released together. The witness observed the final feed through HTTP. The read-before-write interleaving follows from source and was not separately instrumented. The run used Node 24.22.3 and set `LEMPICKA_MINIFLARE` to the existing installation of the pinned dependency. [Worker witness](../../evidence/public/lempicka/gallery.mjs)
- `node --test --test-reporter=spec test/worker.test.js` passed all 15 repository tests on an exact source copy with those dependencies. The gallery test covers a single append to a seeded feed. Live Replicate and deployed Cloudflare KV were outside the review. [test/worker.test.js:118–129](https://github.com/adewale/lempicka/blob/d52cbffa061cc40247fc4cf18e4519fcd731cc19/test/worker.test.js#L118-L129)

The coordinator repeated the unmodified gallery probe nine times. All nine serial controls retained both entries. One overlapping run lost a gallery entry and eight retained both. The probe releases the provider responses together and leaves the two internal KV operations to the runtime scheduler. Exit 1 on the eight overlapping controls means that run did not exhibit the loss. [Per-run observations](../../evidence/public/lempicka/gallery-replays.json)

<!-- audit-record
{"revision":"d52cbffa061cc40247fc4cf18e4519fcd731cc19","read":["README.md","package.json","wrangler.jsonc","specs/lempicka_spec.md","src/index.html","src/index.js","src/prompt.js","test/worker.test.js"],"executions":["Python Playwright and Chromium, two ordinary upload selections with controlled HTTP completions, sequential control B/B/B and overlapping original/result/download B/A/A","Pinned Worker through Miniflare 4.20260518.0 with real local KV and stubbed Replicate: sequential feed [B,A], simultaneous completions both returned 200 and feed [A]","node --test --test-reporter=spec test/worker.test.js: 15 passed"],"findings":[{"class":"witnessed","title":"An earlier upload can replace the current result and download"},{"class":"witnessed","title":"Two successful transforms can leave only one gallery entry"}]}
-->
