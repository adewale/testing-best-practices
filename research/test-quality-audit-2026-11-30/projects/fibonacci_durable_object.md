# adewale/fibonacci_durable_object

Keep the demo’s documented build check. It regenerated types, bundled the Worker and rejected a missing location field. A separate local /message replay reproduced a product defect on the 77th visit to the shared object. It returned 14472334024676220 where the exact Fibonacci term is 14472334024676221.

Frozen default branch `main` at [`32405063ee24`](https://github.com/adewale/fibonacci_durable_object/tree/32405063ee24722dccd059a2a1ac68b7f8f365a0).

## Reviewed scope

The complete frozen tree has 13 files, including one Worker, one browser page, zero test files and zero workflow files. Reviewed the manual build gate, the page’s request and counter display, and sequential state advancement through Worker fetch, Durable Object RPC and SQLite-backed storage. README:1 calls this a simple demonstration. Merged PR #1 explicitly selected type and bundle checks for that lifecycle.

**Manual build verification** — npm run check, maintainer-invoked. package.json:25 chains Wrangler type generation, tsc --noEmit and Wrangler’s dry-run bundle.

Fresh copied sources, Node 20.19.6 (.nvmrc:1), lockfile versions Wrangler 4.51.0 and TypeScript 5.9.3. Clean build exited 0. Omitting a required location exited 2 at the compiler. Frozen exact-SHA check runs and workflow runs were empty. The separate recent-main workflow query also returned no runs.

**Browser demonstration** — npm run dev starts the manual demonstration (src/index.ts:6). Each page load fetches /message and displays the current counter and previous visit (public/index.html:370, public/index.html:377, public/index.html:447).

Inspected the consumer. No checked-in behavioral test or automated browser result. The browser was outside this replay.

**Audit-only Worker and Durable Object replay** — runtime.py starts workerd test with a local service bound to the actual transpiled Worker fetch entry. wrangler.jsonc:12 and wrangler.jsonc:23 identify the SQLite class and namespace reproduced in the local configuration.

Used native Durable Object RPC and on-disk SQLite with a fresh directory per variant. The caller supplied synthetic city metadata. The workerd 2025-11-25 lockfile binary rejected the configured 2025-12-02 compatibility date at startup. The cached 2026-10-06 binary exercised that exact date. No Cloudflare deployment or provider request.

## Findings and retained proof

### The shared counter returns the wrong Fibonacci number on visit 77

Each GET /message advances the same named object and returns its Fibonacci counter and the previous visit. The page displays the returned number.

src/index.ts:68 adds two JavaScript numbers, src/index.ts:84 stores the new record and src/index.ts:127 serializes it. The public fetch path passed every term through visit 76 (8944394323791464) in one process. After reopening the same SQLite directory, the pinned source failed on visit 77, expected 14472334024676221, got 14472334024676220. A scratch alternative read the same healthy numeric prefix, computed with BigInt, and returned exact decimal strings for visits 77 through 80. The response still carried the preceding visit’s counter and city.

Expected behavior comes from package.json:5 names the Fibonacci sequence with location history, src/index.ts:63 fixes the demonstrated seed at 2, and public/index.html:377 displays the result. The oracle computes term F_(visit+2) independently as a sum of binomial coefficients in Python integer arithmetic. It compares the exact JSON value and the digits obtained after normal client JSON parsing.

Repair arithmetic and choose the public representation and legacy-state policy together. Keep a focused transition across the first unrepresentable term. A regression here belongs with the behavior change to the demo.

History comparison — known replay. November 26, product_observations, “The counter first differs from the exact Fibonacci number on visit 77.” November 29, “Visit 77 produces the wrong integer, and visit 1,475 returns null.” This run independently used a binomial oracle and exercised a candidate against numeric state written by the pinned Worker. The later null and the browser-map finding from November 29 were outside this sample.

Evidence classification — witnessed, product behavior.

[public/index.html L377](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/public/index.html#L377) [package.json L5](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/package.json#L5) [src/index.ts L63](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/src/index.ts#L63) [src/index.ts L68](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/src/index.ts#L68) [src/index.ts L84](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/src/index.ts#L84) [src/index.ts L127](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/src/index.ts#L127)

### The documented build check rejects an incomplete visit record

Starting without generated Worker declarations, the manual command regenerates binding types, type-checks the source and dry-runs the bundle.

On Node 20 the clean command listed MY_DURABLE_OBJECT and exited 0. Removing location from the StoredData constructed at src/index.ts:72 produced TS2741 at the compiler and exit 2. The complete tree and README:5 identify zero behavioral tests.

Expected behavior comes from README:5 describes the intended check. package.json:25 defines its stages, tsconfig.json:39 references the generated declarations, and wrangler.jsonc:25 binds FibonacciDurableObject.

Retain the command and the README’s description of its scope. The manual gate remains appropriate for this small example.

History comparison — no finding. The November 23 PR #1 catalogue cites the merged check-script repair and the November 26 retained_checks section verified it at this same revision.

Evidence classification — retained, positive control.

[wrangler.jsonc L25](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/wrangler.jsonc#L25) [tsconfig.json L39](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/tsconfig.json#L39) [package.json L25](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/package.json#L25) [src/index.ts L72](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/src/index.ts#L72) [README L5](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/README#L5)

## Executed checks

**Baseline** — Exit 0. With generated declarations initially absent, the command wrote worker-configuration.d.ts, reported the configured Durable Object binding and exited in dry-run mode.

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 build.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules /tmp/fibonacci-current-audit-ulefa4ue/node20-runtime/node_modules/node-linux-x64/bin baseline
```

**Fault** — Exit 2. Omitting location from the constructed StoredData made tsc report TS2741 before bundling.

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 build.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules /tmp/fibonacci-current-audit-ulefa4ue/node20-runtime/node_modules/node-linux-x64/bin type-fault
```

**Control** — Exit 1 before the test started. Locked workerd 2025-11-25 cannot accept the project’s 2025-12-02 compatibility date.

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 runtime.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules/@esbuild/linux-x64/bin/esbuild /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules/@cloudflare/workerd-linux-64/bin/workerd short
```

**Baseline** — Exit 0. Three visits returned 2, 3 and 5. Previous counters were null, 2 and 3, with the preceding synthetic city and saved timestamp on the latter two requests.

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 runtime.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules/@esbuild/linux-x64/bin/esbuild /tmp/gitgraph-state.TOHbDNJT/node_modules/@cloudflare/workerd-linux-64/bin/workerd short
```

**Fault** — Exit 1 on visit 2. Returning the older saved previous record in place of the displaced current record caused the audit assertion to report “visit 2: previous visit 1 is missing.”

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 runtime.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules/@esbuild/linux-x64/bin/esbuild /tmp/gitgraph-state.TOHbDNJT/node_modules/@cloudflare/workerd-linux-64/bin/workerd history-fault
```

**Allowed** — Exit 0. Swapping the two numeric addends on the scratch copy preserved the three observable counters and prior visits.

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 runtime.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules/@esbuild/linux-x64/bin/esbuild /tmp/gitgraph-state.TOHbDNJT/node_modules/@cloudflare/workerd-linux-64/bin/workerd allowed
```

**Baseline** — Exit 1. Visits 1–76 passed the exact arithmetic and history assertions. On the first request after a process restart, the raw counter’s exact integer value was 14472334024676220, one below the expected value.

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 runtime.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules/@esbuild/linux-x64/bin/esbuild /tmp/gitgraph-state.TOHbDNJT/node_modules/@cloudflare/workerd-linux-64/bin/workerd boundary
```

**Control** — Exit 0. Starting from 76 visits written by the unmodified Worker, the scratch BigInt/decimal implementation continued at 14472334024676221 and reached 61305790721611591 on visit 80 with the matching previous records.

```text
cd /workspace/test-quality-audit-2026-11-30/evidence/public/fibonacci_durable_object && python3 runtime.py ../../../sources/fibonacci_durable_object /tmp/fibonacci-current-audit-ulefa4ue/repo/node_modules/@esbuild/linux-x64/bin/esbuild /tmp/gitgraph-state.TOHbDNJT/node_modules/@cloudflare/workerd-linux-64/bin/workerd candidate
```

## Invariant owner and independent checks

FibonacciDurableObject.getCounter is the creation and update authority. It reads both records at src/index.ts:59, computes the next value at src/index.ts:68 and persists the pair at src/index.ts:80 and src/index.ts:84. StoredData.counter is a number at src/index.ts:29, which permits inexact integers. Exact arithmetic at this single owner plus an explicit wire and storage representation can prevent further rounding. Keep the independent JSON/client display check and the restart from existing state. Already-rounded records need a separately defined recovery policy.

## Proposed pull requests

### Create · Preserve exact Fibonacci values across stored visits

A small product change can fix the shared counter. Specify the JSON form for terms beyond the safe integer range and how to handle existing numeric records. Accept the change when a real local Durable Object resumes from the last exact pair, serves 14472334024676221 on visit 77, and preserves the preceding visit on subsequent requests. The scratch numeric-to-string transition demonstrates one option and changes the JSON field type above the boundary.

The frozen open-PR list is empty. Merged PR #1 changed only README and package.json to add the build check. It did not change the counter or its representation.

## Limits

- The local workerd replay covered sequential requests and a clean process restart. Concurrent requests, interrupted writes, hosted geolocation, map rendering and browser execution were outside the sample.
- The candidate resumed from a healthy pre-boundary database. Recovery of records already affected by rounding or overflow, and compatibility with external clients that require a numeric JSON field, remain unverified.

## Tooling observation

For Workers, record the effective workerd version and compatibility date separately for a green dry-run and for a behavioral probe. Here the locked dry-run succeeded while the same lockfile’s direct runtime refused the date before executing a request.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/README) | `273f5004f638d267931ef67e3dfff11a52aba261` |
| [.nvmrc](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/.nvmrc) | `209e3ef4b6247ce746048d5711befda46206d235` |
| [package.json](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/package.json) | `9cd7d5843ab1454b40cac66715679787fb1b99e1` |
| [package-lock.json](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/package-lock.json) | `34517d98e9c17c64f7b0bdd01478747aceb96dfb` |
| [tsconfig.json](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/tsconfig.json) | `019d5247daf1ab0b8de092d33ba2d3ba73213ec5` |
| [wrangler.jsonc](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/wrangler.jsonc) | `0941e4bda667c1b2d5cb1e0006860f9bc759f7b6` |
| [src/index.ts](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/src/index.ts) | `3f092ad464d379861d4bf3e63bab3097010a7827` |
| [public/index.html](https://github.com/adewale/fibonacci_durable_object/blob/32405063ee24722dccd059a2a1ac68b7f8f365a0/public/index.html) | `3bb5cb916eb2726906afb2ac01b9db5fe36a516a` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [build-baseline.log](../evidence/fibonacci_durable_object/build-baseline.log) | `43547c796fa0f88dba630f8be94c7109372756abc4ff84675372d45bf4864778` |
| [build-type-fault.log](../evidence/fibonacci_durable_object/build-type-fault.log) | `c9d824100dd0e52219bf79df248c07a3bea2ba28bf879e680c965de1a541c451` |
| [build.py](../evidence/fibonacci_durable_object/build.py) | `8ff32bed44f07188efc58be1aae5f6317b2d43ccf7ff65769115a13cacb7605f` |
| [runtime-allowed.log](../evidence/fibonacci_durable_object/runtime-allowed.log) | `47d29b04502e563dbd56909e3576950426573f906aff749d2e1f295194c234cb` |
| [runtime-boundary.log](../evidence/fibonacci_durable_object/runtime-boundary.log) | `299c3eb92ab30ad44a00d575cdcaaa94ba8df81e46d19addbedfc6919c3f21d8` |
| [runtime-candidate.log](../evidence/fibonacci_durable_object/runtime-candidate.log) | `f5a8a6bc89cc403dd015078303836657c14adde27cb329d51cdb437fcc264cea` |
| [runtime-history-fault.log](../evidence/fibonacci_durable_object/runtime-history-fault.log) | `ae68860c44f7a29d702e9e244bddaf5fdc90881978e25f242f056e8990f4fa04` |
| [runtime-locked.log](../evidence/fibonacci_durable_object/runtime-locked.log) | `d900e1da13682ec464bd9861fc936127881bf562ceb9c631f0dda4f3d91fd4ec` |
| [runtime-short.log](../evidence/fibonacci_durable_object/runtime-short.log) | `228d4af11a083ea76f29a19e532775bf347bf0d50b6cc0e6cdbe4306279accf9` |
| [runtime.py](../evidence/fibonacci_durable_object/runtime.py) | `087fddf5f4bb7e90cc40f083e9c44b43e5bdd1718b0b94cac769888cebc738d9` |
| [visits.mjs](../evidence/fibonacci_durable_object/visits.mjs) | `fff571cde07f736a2deffa820c1ad579dbad2ba033e466e74743152284bd68c0` |

The GitHub snapshot returned no check-run records for the frozen commit.

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Add a check script: types, type-check and dry-run bundle](https://github.com/adewale/fibonacci_durable_object/pull/1) | `README` |
