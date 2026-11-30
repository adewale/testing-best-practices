# adewale/vaders

A referral query can select matchmaking without a matchmake parameter. Separately, all 17 room API tests passed a client change that sent matchmaking to a nonexistent route. One of those tests rejected an explicit GET that returned the correct room through the pinned Worker. Both findings concern the browser’s matchmaking entry. The registry and multiplayer convergence tests cover different behavior worth keeping.

Frozen default branch `main` at [`82b8827f9338`](https://github.com/adewale/vaders/tree/82b8827f9338dcdb33d51882124117ff683f5dfe).

## Reviewed scope

The complete frozen tree contains 606 tracked blobs. Of 125 files named *.test.ts, *.test.tsx or *.spec.ts, 50 are web unit files, 16 are browser specs, 12 are Worker files, 29 are terminal-client files, 13 are client-core files and five are shared. Selection follows one user action from URL parsing to the HTTP adapter, Worker dispatcher and existing-room lookup. Local execution covered all 17 room API examples, the nine parseRoute examples and six Worker GET /find examples. The browser routing and matchmaking specs were read for their assertions. Larger specs, App and Worker dependencies were inspected only at the relevant routing, registration, fixture or import sections.

**Web unit tests** — Pushes and pull requests targeting main or master run cd web && npx vitest run at .github/workflows/ci.yml:70. web/vite.config.ts:15 selects jsdom and web/src unit files. The local Vitest 4.1.11 selection used Node for the DOM-independent HTTP and parseRoute functions.

The frozen main push on November 5 ran CI 42038083056. Job 127281359191 succeeded. Its retained log records 650 web tests across 50 files. The latest main branch run in the frozen list was Dependabot on November 26. Locally 17/17 room API and 9/9 selected router tests passed at baseline.

**Worker registry lookup** — The same CI job runs cd worker && bun run test at .github/workflows/ci.yml:67. worker/package.json:13 invokes Vitest. worker/vitest.config.ts:17 maps cloudflare:workers to the repository’s Node shim. The local selection was src/Matchmaker.test.ts -t 'GET /find' with that config.

Exact-revision CI job 127281359191 succeeded, with 563 Worker tests across 12 files in its retained log. Locally all six selected registry tests passed, with 24 other examples excluded by the name filter.

**Chromium matchmaking** — The post-build main push job at .github/workflows/ci.yml:136 runs npx playwright test --project=chromium. web/playwright.config.ts:35 starts local Wrangler and Vite. web/e2e/matchmake-multiplayer.spec.ts:417 uses the actual matchmaking link.

Exact-revision E2E job 127287529329 succeeded November 5 with 26 passed and four skipped. The visual scenario at web/e2e/matchmake-multiplayer.spec.ts:319 skips CI. The membership checks at web/e2e/matchmake-multiplayer.spec.ts:431 and web/e2e/matchmake-multiplayer.spec.ts:442 run in the nonvisual player-count cases. Local trials exercised the parser and HTTP boundary only.

## Findings and retained proof

### An unrelated referral value selects the matchmaking route

The launch URL starts matchmaking when the named matchmake query parameter has value true. An unrelated referral value does not opt the visitor into matchmaking.

web/src/router.ts:7 scans the raw query for a substring. On the unmodified parser /?ref=matchmake%3Dtrue returned launch and /?ref=matchmake=true returned matchmake, although both decode to the same referral and contain no matchmake key. web/src/router.test.ts:33 checks the positive example and web/src/router.test.ts:69 checks a pathname. All nine native parseRoute examples passed. web/src/App.tsx:69 calls the room API when this route is selected. The parser result was observed locally. The React mount was inspected.

Expected behavior comes from specs/web-frontend-spec.md:472 gives the launch-screen default and specs/web-frontend-spec.md:475 assigns automatic matchmaking to /?matchmake=true. The platform URL parser decodes both referral examples to the same single key ref and value matchmake=true. web/src/hooks/useRoute.ts:16 supplies the location to the parser on mount.

Read the named parameter at parseRoute. Add both equivalent referral spellings to its table and retain positive cases with the named flag before or after another parameter. A scratch change using URLSearchParams passed both the old parser examples and the new boundary cases.

History comparison — unmatched in reviewed history. November 26 vaders-05 concerned invitation membership and vaders-02 concerned network reconnection. The November 29 report’s “Where the formation is lost” section concerned restoring wave entities. The November 27 larger-suite record has no Vaders subject. None of these entries identified raw query scanning.

Evidence classification — witnessed, product behavior.

[specs/web-frontend-spec.md L472](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/specs/web-frontend-spec.md#L472) [specs/web-frontend-spec.md L475](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/specs/web-frontend-spec.md#L475) [web/src/hooks/useRoute.ts L16](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/hooks/useRoute.ts#L16) [web/src/router.test.ts L33](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/router.test.ts#L33) [web/src/router.test.ts L69](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/router.test.ts#L69) [web/src/router.ts L7](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/router.ts#L7) [web/src/App.tsx L69](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/App.tsx#L69)

### The matchmaking request test accepts a wrong path and rejects an equivalent GET

A matchmaking request to the configured server uses GET /matchmake and returns the room code and WebSocket URL for the room the server selected. Fetch supports both implicit and explicit GET.

web/src/api/roomApi.test.ts:6 returns a response regardless of which path was requested. Its “calls GET /matchmake” example checks substring membership at web/src/api/roomApi.test.ts:76 and an absent options argument at web/src/api/roomApi.test.ts:78. A scratch change to /matchmake/lobby passed all 17 tests. The actual Worker handler returned 404 on that path without an assets binding. Explicit GET failed only line 78, yet the handler received GET /matchmake, returned 200 and the client produced CLUB42 and ws://game.example/room/CLUB42/ws with either GET spelling.

Expected behavior comes from specs/vaders-spec.md:582 names the endpoint. worker/src/index.ts:214 matches its exact pathname and worker/src/index.ts:229 returns the selected room code. web/src/api/roomApi.ts:19 owns the browser request. The independent local fixture registered CLUB42 with one waiting player via worker/src/Matchmaker.ts:126.

Normalize the intercepted input and options with Request and assert the effective method and complete configured URL. Substituting that assertion in scratch passed all 17 clean cases, rejected /matchmake/lobby at the exact URL comparison and passed all 17 with explicit GET. Keep the selected room and WebSocket URL assertions, the controlled 502 at web/src/api/roomApi.test.ts:81 and the real multi-client flow.

History comparison — related mechanism. November 26 vaders-04 showed a menu sound source matcher accepting reversed behavior and rejecting equivalent source. Here a fetch spy checks a substring and the absence of options. The earlier work did not compare browser HTTP requests with Worker dispatch.

Evidence classification — witnessed, missed fault, rejected allowed change.

[web/src/api/roomApi.test.ts L6](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/api/roomApi.test.ts#L6) [web/src/api/roomApi.test.ts L76](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/api/roomApi.test.ts#L76) [web/src/api/roomApi.test.ts L78](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/api/roomApi.test.ts#L78) [worker/src/Matchmaker.ts L126](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.ts#L126) [web/src/api/roomApi.ts L19](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/api/roomApi.ts#L19) [specs/vaders-spec.md L582](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/specs/vaders-spec.md#L582) [worker/src/index.ts L214](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/index.ts#L214) [worker/src/index.ts L229](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/index.ts#L229)

### Keep the registry eligibility and browser convergence checks

An open room can be matched while full, stale or already-playing rooms are ineligible. Multiple browser clients following the matchmaking link should reach the same room.

worker/src/Matchmaker.test.ts:276 seeds one stale and one fresh room, checks the selected code FRESH1 and the removal from storage. Other selected rows at worker/src/Matchmaker.test.ts:308 and worker/src/Matchmaker.test.ts:319 cover playing and full rooms. All six GET /find rows passed locally. web/e2e/matchmake-multiplayer.spec.ts:431 checks lobby size for each client and web/e2e/matchmake-multiplayer.spec.ts:442 checks each address against the first room. These browser assertions were inspected, with a hosted job receipt only.

Expected behavior comes from worker/src/Matchmaker.ts:191 enrolls waiting rooms with one to three players. worker/src/Matchmaker.ts:227 looks up an eligible room. The public game supports co-op for two to four players at README.md:64.

Keep the registry cases and nonvisual browser player-count cases. A request-shape assertion cannot see which room was selected for two browsers or whether a stale entry was removed from storage.

History comparison — no finding. November 26 vaders-05 retained matchmaking as a separate contract when evaluating invitation tests. Its keeper followed a minted invitation. The browser cases inspected here independently start each client through matchmaking.

Evidence classification — retained, positive control.

[web/e2e/matchmake-multiplayer.spec.ts L431](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/e2e/matchmake-multiplayer.spec.ts#L431) [web/e2e/matchmake-multiplayer.spec.ts L442](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/e2e/matchmake-multiplayer.spec.ts#L442) [worker/src/Matchmaker.test.ts L276](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.test.ts#L276) [worker/src/Matchmaker.test.ts L308](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.test.ts#L308) [worker/src/Matchmaker.test.ts L319](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.test.ts#L319) [worker/src/Matchmaker.ts L191](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.ts#L191) [worker/src/Matchmaker.ts L227](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.ts#L227) [README.md L64](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/README.md#L64)

## Executed checks

**Baseline** — All child processes exited 0. Room API 17/17, parser 9/9, Worker lookup 6/6. Six direct query controls passed. The local client-to-Worker test returned GET /matchmake, 200, CLUB42 and ws://game.example/room/CLUB42/ws. Replacing just the fetch assertion in the scratch unit file also passed all 17.

```text
From the audit root run python3 evidence/public/vaders/replay.py baseline. The script copies the pinned files and existing dependencies, generates build metadata, runs the selected Vitest files and invokes the public parser through route-query.mjs controls.
```

**Control** — The Node assertion exited 1. Both URLs decoded to just ref=matchmake=true. The escaped form opened launch. The unescaped referral value selected matchmake.

```text
python3 evidence/public/vaders/replay.py unrelated-query runs route-query.mjs equivalent-ref on a fresh pinned router.
```

**Fault** — The 17 checked-in tests exited 0. The Worker round trip exited 1 with GET /matchmake/lobby, HTTP 404 and “Failed to matchmake: 404”. With the replacement assertion, the unit file exited 1 at the effective URL comparison, with the other 16 cases green.

```text
python3 evidence/public/vaders/replay.py wrong-path changes only the scratch client endpoint to /matchmake/lobby, then runs the checked-in API file and http-roundtrip.test.ts. It then runs the same 17 cases with the proposed normalized Request assertion.
```

**Allowed** — The checked-in file exited 1 with 16 passes and one failure at web/src/api/roomApi.test.ts:78. The independent Worker test exited 0 with the same GET, path, 200, room code and WebSocket URL as the pinned baseline. The replacement assertion admitted explicit GET, 17/17 and exit 0.

```text
python3 evidence/public/vaders/replay.py explicit-get passes { method: 'GET' } to the same client call and runs the same two files. It also repeats the full API file with the replacement assertion.
```

**Control** — Nine checked-in parser cases, six healthy controls and both equivalent referral spellings exited 0. A true flag worked on either side of another parameter.

```text
python3 evidence/public/vaders/replay.py query-repair changes only the scratch query predicate to read URLSearchParams.get('matchmake') and repeats the parser checks.
```

## Invariant owner and independent checks

parseRoute is the creation point for the Route union consumed by useRoute. Reading the named field once with URLSearchParams excludes ordinary text matches in another parameter before a matchmaking route can be constructed. The Worker’s independent HTTP route and the registry’s eligibility checks still protect distinct inputs. At the fetch test boundary, Request already represents the effective method and URL. No new production HTTP abstraction is needed for that assertion.

## Proposed pull requests

### Create · Read the matchmaking flag as a named query parameter

The web router owns the opt-in decision. Change its predicate and add two equivalent referral spellings alongside the supported true flag with unrelated parameters in either order. The paired referral case should fail before the change and pass afterwards.

Frozen PR #7 changes difficulty tuning, simulation, shared state and a game-state surface check across 36 verified paths. PR #17 changes only GitHub Actions pins in .github/workflows/ci.yml. Neither changes the web router or its tests.

### Create · Test the effective HTTP request for web matchmaking

The browser API test owns request construction. Assert the complete URL and normalized GET while retaining the response and error checks. The case should fail for /matchmake/lobby and pass both GET spellings. Keep browser convergence and Worker room eligibility as independent tests.

Frozen PR #7 does not touch web/src/api/roomApi.test.ts or worker/src/index.ts. Its Worker changes concern balance and simulation. PR #17 is limited to CI action versions. Both frozen PR file lists are verified and complete.

## Limits

- The local web selection used Node 24.22.3 and Vitest 4.1.11. The cached dependencies omit jsdom, React and the Vite React plugin. The checked-in web config, its global setup, the 11 navigateTo examples and a full local Chromium/Wrangler game were outside the executed selection.
- The local Worker used the repository’s Durable Object shim, in-memory storage and namespace routing to a real Matchmaker instance. No static-assets binding was provided. Its 404 is specific to that fallback. The wrong path misses the matchmaking handler in either configuration. Browser behavior for the referral input is inferred from the mounted caller after the observed parser result.

## Tooling observation

The same wrong path and explicit GET distinguished the old unit assertion, its replacement, and the Worker’s actual response. Including the independently configured origin made the repaired test report the exact wrong URL. This comparison fit a focused run without replaying multiplayer gameplay.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [CLAUDE.md](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/CLAUDE.md) | `2354e85bf7140b3f41e0f5054e0e7bf9c02c7874` |
| [README.md](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/README.md) | `24624af7ac6f3d60d28d86a457f3974095236f42` |
| [.github/workflows/ci.yml](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/.github/workflows/ci.yml) | `97f28f516c99ace21bd51c489b9b9e523482c855` |
| [package.json](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/package.json) | `865665d983803227b40c317d0df7c00e759307bb` |
| [specs/web-frontend-spec.md](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/specs/web-frontend-spec.md) | `153a1c1981ee895bbfde815fe5ad945aa26445ec` |
| [specs/vaders-spec.md](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/specs/vaders-spec.md) | `7aa3ae530634b2f9ffcea954a89cb313664cf150` |
| [web/package.json](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/package.json) | `f0f3ee1242bb2cd2831e16ce44bf01247b70711e` |
| [web/vite.config.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/vite.config.ts) | `4a3b0b2b9079b2e694773108f7b2e698ab06e696` |
| [web/vitest.global-setup.mjs](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/vitest.global-setup.mjs) | `ee5e81401888f284f67b78d4761171b6375c7bd2` |
| [web/playwright.config.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/playwright.config.ts) | `84d9c0108c1af643c5425b2e24dca0807f2f0b54` |
| [web/src/App.tsx](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/App.tsx) | `7dbbba464b6be3ef65cb026010a1f36eccb4fda5` |
| [web/src/hooks/useRoute.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/hooks/useRoute.ts) | `a9ea7cc2ea3747211214ad612b2d3fc4b58f8e2e` |
| [web/src/router.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/router.ts) | `ce24913768838d344edb1951c5517a7fa6bdef8e` |
| [web/src/router.test.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/router.test.ts) | `1c7680c6e41e18c8ed4fea68f71973ca2759af44` |
| [web/src/api/roomApi.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/api/roomApi.ts) | `4f97fdc95b6b77ac4e6e64a26de5efe5c7d7075b` |
| [web/src/api/roomApi.test.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/src/api/roomApi.test.ts) | `94263a82779d1bbacae199f4f2b483f4b3105909` |
| [web/e2e/url-routing.spec.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/e2e/url-routing.spec.ts) | `dc7642110a2c01b31786d9a23d7579f0e45fb8c7` |
| [web/e2e/matchmake-multiplayer.spec.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/web/e2e/matchmake-multiplayer.spec.ts) | `46060b2a469e4544d805a242a9d0ba9193528b14` |
| [worker/package.json](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/package.json) | `1792b7465d2466449b2fdfe95e72e950b5de3f70` |
| [worker/vitest.config.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/vitest.config.ts) | `0960ea53440d982a9174c4cbeb83b4c55b4973e6` |
| [worker/src/index.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/index.ts) | `1182ef5ea6c69c2a3e030665ff3b6f6d02961977` |
| [worker/src/Matchmaker.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.ts) | `ffc1fc44352f6eda3d7eb545e7c4d924419567b4` |
| [worker/src/Matchmaker.test.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/Matchmaker.test.ts) | `d0da679f220284cc24f84350a9281edfbfffbb5b` |
| [worker/src/matchmaking.pbt.test.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/matchmaking.pbt.test.ts) | `dda780015ddab99b8ab57cb948889273ac5e0ffe` |
| [worker/src/test-utils.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/test-utils.ts) | `d7288702c60729cbff2b9bfaa591d6341741fa87` |
| [worker/src/mocks/cloudflare-workers.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/mocks/cloudflare-workers.ts) | `ef0adf224ee24c4cb2fc0c0facc03a7863961925` |
| [worker/src/GameRoom.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/GameRoom.ts) | `4cbca3ca551e9dae63eb378f9065efa20bccaf8c` |
| [worker/src/env.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/env.ts) | `557cb1450263e50f12e65ff808e282885378f142` |
| [worker/src/logger.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/logger.ts) | `f04e4e440b08185974fcd61661c23bd1710b70d1` |
| [worker/src/game/reducer.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/game/reducer.ts) | `50e3145c60c038aad105c6e1281f07fc09a16625` |
| [worker/src/game/scaling.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/worker/src/game/scaling.ts) | `b024febe7ec715a06baab0814f8fa2422b489414` |
| [shared/protocol.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/shared/protocol.ts) | `2cd2f4b7e53db8981ec170424ca2f366d55ba566` |
| [shared/state-defaults.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/shared/state-defaults.ts) | `000102d6760852f22c1db0d0a3127e9ab96d3526` |
| [shared/types.ts](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/shared/types.ts) | `fca3ad007d34dfb2d20723e8530a519e48b98692` |
| [scripts/write-build-info.mjs](https://github.com/adewale/vaders/blob/82b8827f9338dcdb33d51882124117ff683f5dfe/scripts/write-build-info.mjs) | `3c1b29937101e9a334b07b1b85e9a767f7842972` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [http-roundtrip.test.ts](../evidence/vaders/http-roundtrip.test.ts) | `fdd389abae6f0600e7ee94287be8e7c59d9d8953e11f91aefffc21e41777c655` |
| [observed.txt](../evidence/vaders/observed.txt) | `209e876b5b9a73279f425b574c478087542235cc4f07028bfd88c3e57ba8f91d` |
| [replay.py](../evidence/vaders/replay.py) | `a1bd67fd14f70d3121a549ed9c53effc2e2e274332def392906c3ab8c47f909c` |
| [route-query.mjs](../evidence/vaders/route-query.mjs) | `4020c6a8b50488e916cb7703d745bffe9593c4145be6c22ced5b20d02effb9ff` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, actions/setup-go - Update #1733435206](https://github.com/adewale/vaders/actions/runs/45900177296) | dynamic | success |
| [github_actions in /. - Update #1733435114](https://github.com/adewale/vaders/actions/runs/45900173058) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/setup-go - Update #1717305845](https://github.com/adewale/vaders/actions/runs/44621811223) | dynamic | success |
| [github_actions in /. - Update #1717305768](https://github.com/adewale/vaders/actions/runs/44621808165) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/setup-go - Update #1699294089](https://github.com/adewale/vaders/actions/runs/43313236144) | dynamic | success |
| [github_actions in /. - Update #1699293979](https://github.com/adewale/vaders/actions/runs/43313228423) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/setup-go - Update #1684008016](https://github.com/adewale/vaders/actions/runs/42115391763) | dynamic | success |
| [github_actions in /. - Update #1684007946](https://github.com/adewale/vaders/actions/runs/42115386847) | dynamic | success |
| [github_actions in /. - Update #1683225158](https://github.com/adewale/vaders/actions/runs/42038093953) | dynamic | success |
| [github_actions in /. - Update #1683225065](https://github.com/adewale/vaders/actions/runs/42038091406) | dynamic | success |
| [Action pinning](https://github.com/adewale/vaders/actions/runs/42038082906) | push | success |
| [CI](https://github.com/adewale/vaders/actions/runs/42038083056) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#3 Add comprehensive multiplayer test suite](https://github.com/adewale/vaders/pull/3) | `worker/src/Matchmaker.test.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#17 Bump the github-actions group with 3 updates](https://github.com/adewale/vaders/pull/17) | 1 |
| [#7 Add difficulty curve explorer tool for game balance tuning](https://github.com/adewale/vaders/pull/7) | 36 |
