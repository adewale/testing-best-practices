# adewale/garten

Destroying a Garten instance from its first pause listener still calls the next listener after the canvas has been removed. Both exported emitters also deliver to a listener cleared during the current emission. The 40 existing emitter and controller tests pass. The existing snapshot test does catch listeners added during delivery.

Frozen default branch `main` at [`1bc6720bf249`](https://github.com/adewale/garten/tree/1bc6720bf249c94957c3c3afd1f787b163dd601d).

## Reviewed scope

The frozen tree contains 72 blobs, including 18 Vitest files and two Playwright specifications. The local sample ran all 11 EventEmitter and 29 Garden cases. The selected contract was listener membership during synchronous emission and teardown. The browser sample inspected the path-discard and idle-resize pixel assertions. Growth calculation and pool suites were inspected during selection and were outside the local run.

**Vitest emitter and controller** — On main pushes, PRs and manual dispatches, .github/workflows/ci.yml:23 runs npm run verify. package.json:48 includes vitest run, and vitest.config.ts:7 selects both sampled files.

Exact main push run 42037460597, job 127279208296, succeeded on November 5. It is also the latest CI workflow in the captured branch window. Locally, Vitest 4.1.11 ran both files under jsdom on Node 24.22.3 and all 40 passed.

**Chromium visual and canvas contract** — .github/workflows/ci.yml:38 runs npm run test:e2e. playwright.config.ts:21 selects both the visual and contract projects. tests/contract/canvas-contract.spec.ts:50 checks painted versus discarded paths, and tests/visual/garden.spec.ts:240 requires plant pixels and agreement with a fresh bitmap.

Exact run 42037460597, job 127279207702, succeeded. These independent image and platform checks were inspected and were not rerun locally.

**Manual core mutation** — .github/workflows/ci.yml:53 selects workflow_dispatch. package.json:53 scopes the command to defaults, palettes, growth progress and plant generation.

Exact push run 42037460597, job 127279210377, was skipped as configured. The core selection excludes EventEmitter. No local mutation campaign.

## Findings and retained proof

### Bulk listener removal during dispatch still invokes a removed subscriber

An earlier callback can remove pending listeners during the same emission. Clearing one event preserves other events. A replacement registration begins receiving on the next emission. Garten teardown clears all its listeners.

src/EventEmitter.ts:140 and src/EventEmitter.ts:248 consult the captured Set. src/EventEmitter.ts:169 and src/EventEmitter.ts:258 remove the registry entry while leaving that Set intact. The model at src/EventEmitter.test.ts:65 only allows off, throw or no action inside handlers and runs removeAll between commands at src/EventEmitter.test.ts:148. The controller test destroys between command sequences at src/Garden.test.ts:628. With pinned source, both emitters delivered an extra 'removed 1' after event-specific and global clears. A pause listener called destroy() through src/Garden.ts:270. The canvas was gone when the log still showed ['first','removed']. Five contract cases failed. Two controls clearing the other event passed. A scratch dispatch guard checking current registry ownership passed all 47 cases.

Expected behavior comes from src/EventEmitter.test.ts:11 explicitly requires skipping listeners removed by an earlier handler. src/EventEmitter.ts:135 gives the same dispatch rule and src/EventEmitter.ts:167 documents bulk removal. README.md:247 describes teardown for unmount. src/Garden.ts:588 clears the registry during destroy().

Make both emitters consult current membership during delivery. Extend the existing sibling dispatch cases with removal, re-registration and unrelated-event preservation. Keep one controller teardown case to exercise the public path.

History comparison — related mechanism. November 26 garten-03 concerned a per-subscription unsubscribe handle removing the wrong registration for a shared callback. This case uses distinct callbacks, discards a whole event set and still dispatches from its old contents. The November 29 section “One seek from a progress listener publishes completion twice” concerned the controller frame resuming after re-entry. November 23 PR #2 introduced the timing command model. None of these reviewed records reported this bulk-removal delivery.

Evidence classification — witnessed, product behavior, missed fault.

[src/EventEmitter.test.ts L11](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.test.ts#L11) [src/EventEmitter.test.ts L65](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.test.ts#L65) [src/EventEmitter.test.ts L148](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.test.ts#L148) [src/EventEmitter.ts L135](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L135) [src/EventEmitter.ts L167](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L167) [src/EventEmitter.ts L140](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L140) [src/EventEmitter.ts L248](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L248) [src/EventEmitter.ts L169](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L169) [src/EventEmitter.ts L258](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L258) [src/Garden.test.ts L628](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.test.ts#L628) [src/Garden.ts L588](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L588) [src/Garden.ts L270](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts#L270) [README.md L247](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/README.md#L247)

### The sibling snapshot tests catch immediate delivery to newly registered listeners

A listener added by a running handler first becomes eligible on a subsequent emission.

The in-handler registration at src/EventEmitter.test.ts:227 and exact count at src/EventEmitter.test.ts:232 caught live Set iteration in both classes. Each received 50 registrations against the expected one. Both whole test files also accepted Array.from(listeners) as an equivalent snapshot, 40 of 40 passing.

Expected behavior comes from src/EventEmitter.ts:135 documents the delivery snapshot. src/EventEmitter.test.ts:215 exercises the public API of both exported classes with a pinned zero-other-listener example.

Retain the paired assertions and pinned example. Preserve the snapshot rule while repairing next-listener membership.

History comparison — no finding. November 26 retained the adjacent once/re-entry property at src/EventEmitter.test.ts:174. The present controls exercised the added-during-dispatch property at src/EventEmitter.test.ts:215.

Evidence classification — retained, positive control.

[src/EventEmitter.test.ts L215](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.test.ts#L215) [src/EventEmitter.test.ts L227](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.test.ts#L227) [src/EventEmitter.test.ts L232](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.test.ts#L232) [src/EventEmitter.ts L135](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts#L135)

## Executed checks

**Baseline** — Exit 0. All 40 existing tests passed.

```text
From the audit root run python3 evidence/public/garten/replay.py. The native-baseline step runs npm run test:run -- --no-color --maxWorkers=1 src/EventEmitter.test.ts src/Garden.test.ts in a temporary copy of the pinned source.
```

**Allowed** — Exit 0. All 40 existing tests passed with the alternative snapshot implementation.

```text
The allowed-snapshot step in python3 evidence/public/garten/replay.py runs the same native command after replacing the two snapshot spreads with Array.from(listeners).
```

**Fault** — Exit 1. Both sibling assertions received 50 rather than 1 on pinned example [0]. Nine unselected tests were filtered.

```text
The fault-live-iteration step in python3 evidence/public/garten/replay.py uses live Set iteration in the two scratch emitters, then runs npm run test:run -- --no-color --maxWorkers=1 src/EventEmitter.test.ts -t 'a listener added during an emit'.
```

**Allowed** — Exit 0. Both emitters completed delivery to the second progress listener and suppressed the separately cleared play listener.

```text
The allowed-other-event step in python3 evidence/public/garten/replay.py restores pinned production, appends emitter-cases.ts in scratch and runs the 'another event is cleared' cases.
```

**Control** — Exit 1. Five of five selected assertions failed. Both emitters delivered 'removed 1' after event-specific and global removal. The controller delivered the removed pause listener after the canvas was gone.

```text
The pinned-delivery step in python3 evidence/public/garten/replay.py runs both scratch-augmented Vitest files with -t 'skips removed listeners after clearing|audit: destroy in a pause'. Fixtures are emitter-cases.ts and controller-case.ts in the evidence directory.
```

**Control** — Exit 0. All 47 cases passed, including the 40 existing cases, four emitter removal cases, the controller teardown case and both unrelated-event controls.

```text
The ownership-control step in python3 evidence/public/garten/replay.py checks that the captured listener Set is still the registered Set before dispatch. It reruns both complete scratch-augmented files with the original npm test:run entry.
```

## Invariant owner and independent checks

Each emitter's registry owns the current event-to-listener-set association. A dispatch snapshot preserves enrollment order. Before the next callback, delivery can check that the registry still owns that set and the individual listener remains a member. This allows bulk removal, replacement and future subscriptions to use the same authority. Keep independent controller teardown and real-canvas behavior checks.

## Proposed pull requests

### Create · Stop pending listener delivery after bulk unsubscription or Garten teardown

One emitter ownership change covers event-specific and global clearing in both classes. Add the sibling cases and one public pause/destroy witness. Acceptance requires skipping the removed callback, delivering a replacement only on the next emission and continuing delivery when another event is cleared.

Open #9 at frozen head a5d0bc3cb9882e6254b7fa424a4ba9f1a1af8388 only bumps checkout, setup-node and upload-artifact in .github/workflows/ci.yml. Its verified, untruncated one-file scope has no listener or test change.

## Limits

- The controller witness uses the repository's jsdom canvas double and fake frame clock at src/Garden.test.ts:169. It establishes callback order and canvas removal in that tier. Browser pixel behavior has a separate successful exact-SHA CI receipt.
- Local execution covered two Vitest files on Node 24. CI configures Node 20. The rest of Vitest, type checking, build, distribution syntax and Chromium were not rerun locally.
- The input records the first 100 latest-name checks, up to 20 exact-SHA and 12 recent branch workflow runs, and jobs for three recent distinct branch workflows. The newest captured branch jobs are Dependabot. The November 5 exact-SHA rows establish the product CI statuses.

## Tooling observation

When a command model permits callbacks, compare the actions its callbacks can take with the actions available between commands. Here removeAll appeared in the latter list only, despite an explicit same-emission removal rule.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/.github/workflows/ci.yml) | `2dcbbac09ca44e9d65d0757a902c4b255129590d` |
| [CLAUDE.md](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/CLAUDE.md) | `1bd89bd9077c772118eb97713bc0b95ca0d70782` |
| [README.md](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/README.md) | `ca7d48844cd5bfd832cc239fed826dcb966611f9` |
| [TESTING.md](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/TESTING.md) | `e7482f4eea3a3e2d5212293384a16cfbc8c1a6aa` |
| [package.json](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/package.json) | `3fb04ca672bd4ba0b876a1845c46cd3a4750fcea` |
| [package-lock.json](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/package-lock.json) | `19f418b7ff562c8f9aed1f870790403ccec7f69e` |
| [playwright.config.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/playwright.config.ts) | `ca18b590ca9d5b377091327659a72f76e770d21e` |
| [tsconfig.json](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/tsconfig.json) | `ded442f4238cf09708987eb79f77b9adc51e0fc1` |
| [vitest.config.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/vitest.config.ts) | `3967c51faf48aea9838c39f4dede3b9a201fb7a8` |
| [src/EventEmitter.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.ts) | `1e93d21bd777ebd1ac23f7cb3f84716c610c5878` |
| [src/EventEmitter.test.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/EventEmitter.test.ts) | `e01f77be34af9deae51fbdb05b74b6d479f58f1b` |
| [src/Garden.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.ts) | `e3f97e4a0e535f5d54f60e95a544ad47114b197c` |
| [src/Garden.test.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/Garden.test.ts) | `581de5ef58cf32d532f16b1fe0ddaa3ec2a23b0f` |
| [src/index.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/index.ts) | `537964be60a1f014e08eadb4ea4e122aea14c9c8` |
| [src/types.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/types.ts) | `5816726c6cc47b0cc6feacda11ede9b3f4d6bc3e` |
| [src/GrowthProgress.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/GrowthProgress.ts) | `2cc2420a89fc7bc1c16650c69081aa8818a8ab40` |
| [src/GrowthProgress.test.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/GrowthProgress.test.ts) | `b9e584310941fd5e6edeb5f67af16b23a4106647` |
| [src/GrowthProgressPool.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/GrowthProgressPool.ts) | `2abbd4125f087432e7e8b2a4fa6b5adca886efe2` |
| [src/GrowthProgressPool.test.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/src/GrowthProgressPool.test.ts) | `5e35590b5d07b02cc0ae891bf3db435e9b1b7d2c` |
| [tests/contract/canvas-contract.spec.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/tests/contract/canvas-contract.spec.ts) | `5d3b587488f854d541a32399c5c8b628b08e8610` |
| [tests/visual/garden.spec.ts](https://github.com/adewale/garten/blob/1bc6720bf249c94957c3c3afd1f787b163dd601d/tests/visual/garden.spec.ts) | `91baae50dffb530d85ee3e89a7b2210fb0d886ec` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [allowed-other-event.txt](../evidence/garten/allowed-other-event.txt) | `fd93d33f59b5aca51a2fd6193fbdef13505ab8cec79edfac739cf7f5fa3c88a9` |
| [allowed-snapshot.txt](../evidence/garten/allowed-snapshot.txt) | `97f3948f1f3f7d301940b640e4264e6a3628b1bf7d09875d5575d2fc189bac5e` |
| [controller-case.ts](../evidence/garten/controller-case.ts) | `63fbd8cfa010c7a88ed6b282a627fd96b1629babe9b75f220777075f8483a05c` |
| [emitter-cases.ts](../evidence/garten/emitter-cases.ts) | `8d27749e0bac0cd8a7341926acdb97ed8476ddbc58cf3801628c196713ece45b` |
| [fault-live-iteration.txt](../evidence/garten/fault-live-iteration.txt) | `f8d22b63404463db3cba1af955eae44a408dd00598f407f614fd86e5a096d35a` |
| [native-baseline.txt](../evidence/garten/native-baseline.txt) | `3cd5535b29dbcc11f0375951f28aad603d28ff3db195dc6c982772b21bee4d68` |
| [ownership-control.txt](../evidence/garten/ownership-control.txt) | `909865eef6b56a14e0df0850f1b34935e45fa3b6c3c1eff89724b7d5f25c292c` |
| [pinned-delivery.txt](../evidence/garten/pinned-delivery.txt) | `8c2586673af3e068f2166da3ed04186b4fd44d6f94fb01853d7161c251544f6b` |
| [replay.py](../evidence/garten/replay.py) | `fd58ea5772cb6e0e16b0f4e9f1e87e7e91e41859257390ee50932fc3dbde1c8b` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact - Update #1731806144](https://github.com/adewale/garten/actions/runs/45758123158) | dynamic | success |
| [github_actions in /. - Update #1731806054](https://github.com/adewale/garten/actions/runs/45758120691) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact - Update #1715787726](https://github.com/adewale/garten/actions/runs/44461495293) | dynamic | success |
| [github_actions in /. - Update #1715787649](https://github.com/adewale/garten/actions/runs/44461493011) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact - Update #1697527023](https://github.com/adewale/garten/actions/runs/43157806971) | dynamic | success |
| [github_actions in /. - Update #1697526925](https://github.com/adewale/garten/actions/runs/43157805500) | dynamic | success |
| [github_actions in /. - Update #1683220125](https://github.com/adewale/garten/actions/runs/42037470671) | dynamic | success |
| [github_actions in /. - Update #1683220136](https://github.com/adewale/garten/actions/runs/42037471159) | dynamic | success |
| [Action pinning](https://github.com/adewale/garten/actions/runs/42037460541) | push | success |
| [CI](https://github.com/adewale/garten/actions/runs/42037460597) | push | success |
| [pages build and deployment](https://github.com/adewale/garten/actions/runs/42037459693) | dynamic | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#9 Bump the github-actions group with 3 updates](https://github.com/adewale/garten/pull/9) | 1 |
