# Garten loses its reduced-motion image and can publish completion twice

Reviewed `adewale/garten` at `1bc6720bf249c94957c3c3afd1f787b163dd601d`. The scope was the public `Garten` controller, its renderer and synchronous event delivery. Both findings were witnessed through the exported class in Chromium. [src/index.ts:1–10](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/index.ts#L1-L10)

## Witnessed — changing opacity removes a reduced-motion garden's plants

Garten promises a fully grown static image for users who prefer reduced motion. With a 10-second garden, the constructor displayed that image, but the controller reported `complete`, zero elapsed seconds and zero progress. After `setOptions({ opacity: 0.6 })`, the canvas bitmap exactly matched a fresh garden rendered at time zero. The number of painted pixels above the ground fell from 5,417 to zero. A second garden with the same seed, explicitly completed by `seek(10)`, retained its full bitmap after the identical opacity change. [README.md:176–192](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/README.md#L176-L192) · [Recorded pixels and controls](../../evidence/public/garten/observations.json)

| Transition | Who owns the position used by the next reader |
|---|---|
| Construct with reduced motion → static complete | The constructor sets the playback tag to `complete`. The renderer converts 100% progress to the duration and paints that position. The controller's separate elapsed field retains its initial zero. [src/Garden.ts:38–43](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L38-L43) · [src/Garden.ts:76–89](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L76-L89) · [src/Renderer.ts:305–311](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Renderer.ts#L305-L311) |
| Static complete → visual option edit | The controller redraws from its elapsed field, the same field used by the public progress getter. This writes the start frame over the completed scene. [src/Garden.ts:381–389](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L381-L389) · [src/Garden.ts:527–534](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L527-L534) |

A completed playback state can supply the end position directly to drawing and progress readers. Explicit `play()` from a completed garden can still start a new run at zero. The browser preference query and the renderer's cache for restoring a resized bitmap serve independent purposes. [src/Garden.ts:225–246](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L225-L246) · [src/Environment.ts:181–190](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Environment.ts#L181-L190) · [src/Renderer.ts:120–150](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Renderer.ts#L120-L150)

## Witnessed — one seek from a progress listener publishes completion twice

On the first progress event before the end, a caller ran `garden.seek(10)` once. The observed state events were `playing → complete → complete`. Both the configured `onComplete` callback and the subscribed `complete` handler ran twice. Deferring the same call by one microtask produced `playing → complete` and one notification through each interface. The public type describes a state-change callback as firing when the playback state changes. [src/types.ts:307–320](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/types.ts#L307-L320) · [Recorded event sequences](../../evidence/public/garten/observations.json)

| Transition | Who can publish completion |
|---|---|
| Playing frame → progress listener → seek to end | The frame synchronously calls subscribers. The listener's seek renders the end, transitions to `complete` and publishes its notifications. [src/Garden.ts:121–137](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L121-L137) · [src/EventEmitter.ts:131–146](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L131-L146) · [src/Garden.ts:319–333](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L319-L333) |
| Listener returns → original frame continues | The frame reads the new end time, assigns `complete` again and publishes its own notifications. [src/Garden.ts:135–152](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L135-L152) |

Route both paths through a single completion operation. Only a successful transition into `complete` should own its notifications. A frame that resumes after a public callback should verify it still owns the current playback operation before drawing or scheduling work. The seek boundary still needs to validate and clamp caller-supplied time. [src/Garden.ts:295–317](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L295-L317)

## Checks and limits

The witness bundled the pinned `src/index.ts` in memory with esbuild 0.27.2 and ran it through Playwright 1.60.0 in Chromium 156.0.8078.79. Playwright emulated the reduced-motion preference. Drawing, image reads, frame scheduling, microtasks and event delivery used the browser and the production library. Both controls passed and both contract checks failed, yielding exit 1. To rerun with the cached dependencies from this audit, run the following from the evidence directory. [Witness](../../evidence/public/garten/witness.cjs) · [Complete observations](../../evidence/public/garten/observations.json)

```sh
NODE_PATH=/tmp/garten-audit-3z7byipm/repo/node_modules \
CHROMIUM_EXECUTABLE_PATH=/usr/bin/chromium \
node witness.cjs /workspace/state-audit-2026-11-29/sources/garten
```

In a temporary copy of the verified source, Vitest 4.1.11 ran four nearby tests with the command below. All four passed and the filter excluded 26. The reduced-motion test checks initial drawing and explicit replay. The lifecycle command model constructs its gardens with reduced motion disabled and issues commands between observations. The review covered one browser, one seed and non-looping playback. The full suite and other browsers were unrun. [src/Garden.test.ts:806–844](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.test.ts#L806-L844) · [src/Garden.lifecycle.property.test.ts:280–325](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.lifecycle.property.test.ts#L280-L325)

```sh
node_modules/.bin/vitest run src/Garden.test.ts src/Garden.lifecycle.property.test.ts \
  -t 'renders the fully grown garden without animating|re-renders visual-only option changes while paused|supports unsubscribe and once|keeps timed playback coherent'
```

<!-- audit-record
{"revision":"1bc6720bf249c94957c3c3afd1f787b163dd601d","read":["README.md","package.json","src/index.ts","src/Garden.ts","src/Renderer.ts","src/EventEmitter.ts","src/Environment.ts","src/types.ts","src/defaults.ts","src/constants.ts","src/Garden.test.ts","src/Garden.lifecycle.property.test.ts","vitest.config.ts"],"executions":["Bundled the pinned src/index.ts and ran evidence/public/garten/witness.cjs in Chromium 156.0.8078.79. Both controls passed. Two contract assertions failed (exit 1).","Vitest 4.1.11 ran four selected cases from src/Garden.test.ts and src/Garden.lifecycle.property.test.ts in a temporary source copy. Four passed, 26 filtered out (exit 0)."],"findings":[{"class":"witnessed","title":"Changing opacity removes the completed reduced-motion garden's plants"},{"class":"witnessed","title":"One seek from a progress listener publishes completion twice"}]}
-->
