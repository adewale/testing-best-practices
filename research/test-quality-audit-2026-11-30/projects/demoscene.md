# adewale/demoscene

The pinned deploy command stopped before publication when a migration was missing. Five selected tests stayed green when publication moved ahead of the failing check and when the checker omitted the latest migration. The first fault still returned exit 1 after requesting publication, so the exit code alone misses the effect.

Frozen default branch `main` at [`fb67120832a7`](https://github.com/adewale/demoscene/tree/fb67120832a75fb8457a0523fccda068ef8fc3bd).

## Reviewed scope

The frozen tree has 1,622 blobs, including 1,523 corpus-cache files. Its 21 test files comprise 15 unit, three component, two Worker integration and one browser spec. The sample covers the two unit files that own deployment sequencing and the migration-name difference, the actual npm deploy script and the Node checker it invokes. Other application behavior was outside the sample.

**Deployment configuration and migration unit tests** — npm run test:unit selects both files via vitest.unit.config.ts:5. package.json:24 also runs this suite in test:fast before deployment.

Fresh reduced run of the two unchanged files yielded 5/5 using Vitest 4.1.5 and fast-check 4.7.0 under Node. The repo's jsdom setup was unavailable locally. README.md:227 documents developer-run checks. The frozen tree has no Actions workflow and the November 30 query found zero exact-SHA checks, exact workflow runs or recent main runs.

**Migration verification and deploy sequencing** — npm run deploy invokes test:fast, db:migrate:remote, db:check:remote and Wrangler in package.json:31. The checker runs node scripts/check-remote-migrations.mjs via package.json:28.

Real npm and its shell ran both pinned migration commands. Local fixture executables supplied fast-gate status, Wrangler results and publication records. All seven applied names led to a publication request. Six applied names produced the seventh filename and exit 1 before publication.

**Worker, browser and coverage** — npm run test:worker selects two integration files at vitest.worker.config.ts:24. npm run test:e2e uses the local Wrangler server at playwright.config.ts:12. Coverage invokes both Vitest configurations.

Unrun in this sample. Historical PR job 111993056718 passed 115 unit/component and 57 Worker cases at 8b9aa254702cd67f1125252e6b00ae514e139636 on October 5. PR #3 reports coverage on its own head. Neither is a hosted receipt for this pin.

## Findings and retained proof

### Deploy ordering tests accept publication before verification and reject harmless spacing

A failed fast gate prevents remote migration operations. A missing remote migration prevents the Worker publication request.

tests/unit/deploy-config.test.ts:24 compares application and publication positions. tests/unit/deploy-config.test.ts:33 requires one exact command prefix. Swapping only verification and publication in package.json:31 kept 5/5 selected tests green. The changed script requested publication before reporting the missing seventh filename and exiting 1. Adding one space between npm and run caused the prefix test to fail even though the recorded complete, stale and failed-fast traces matched the pin exactly.

Expected behavior comes from README.md:227 requires the fast gate first. LESSONS_LEARNED.md:88 records the stale-schema incident and LESSONS_LEARNED.md:90 requires every deploy to apply and verify remote migrations first.

Assert which effects occurred and their order, including the absence of a publication request after verification fails. Keep the fast-gate failure case and the intended DB binding, remote mode and config arguments.

History comparison — related mechanism. November 26 demoscene-02 covered the separate runtime helper import. This control changes only package orchestration and catches an early publication despite a failing final status. November 26 demoscene-05 and PR #3 concern repeated test:full invocations.

Evidence classification — witnessed, missed fault, rejected allowed change.

[tests/unit/deploy-config.test.ts L24](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/tests/unit/deploy-config.test.ts#L24) [tests/unit/deploy-config.test.ts L33](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/tests/unit/deploy-config.test.ts#L33) [LESSONS_LEARNED.md L88](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/LESSONS_LEARNED.md#L88) [LESSONS_LEARNED.md L90](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/LESSONS_LEARNED.md#L90) [package.json L31](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/package.json#L31) [README.md L227](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/README.md#L227)

### The unit example and property exercise a copy of the deployment helper

The CLI must identify every tracked SQL migration missing from the applied-name list and stop deployment when any remain.

tests/unit/pending-migrations.test.ts:4 imports src/lib/pending-migrations.ts:1. scripts/check-remote-migrations.mjs:6 imports scripts/lib/pending-migrations.mjs:1 instead. Omitting the last local filename from the latter kept 5/5 selected tests green while the CLI called the six-of-seven fixture up to date and publication was requested. Pointing the existing tests at the runtime helper made both the literal example and the property fail on that same fault. Both passed on the pristine helper and with equivalent array membership.

Expected behavior comes from LESSONS_LEARNED.md:90 establishes deployment verification. tests/unit/pending-migrations.test.ts:20 independently names a missing file. The local control supplies six applied names for the seven tracked SQL filenames.

Share one implementation between the CLI and the existing unit tests. Keep the example and property together with the CLI's distinct diagnostic and process-status checks.

History comparison — known replay. November 26 demoscene-02 identified the same disconnected helper. The current off-by-one fault and import-repair control independently reproduce it. The November 29 Demoscene state report concerns a separate queue-send failure.

Evidence classification — witnessed, missed fault.

[tests/unit/pending-migrations.test.ts L20](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/tests/unit/pending-migrations.test.ts#L20) [tests/unit/pending-migrations.test.ts L4](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/tests/unit/pending-migrations.test.ts#L4) [scripts/check-remote-migrations.mjs L6](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/scripts/check-remote-migrations.mjs#L6) [scripts/lib/pending-migrations.mjs L1](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/scripts/lib/pending-migrations.mjs#L1) [src/lib/pending-migrations.ts L1](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/src/lib/pending-migrations.ts#L1) [LESSONS_LEARNED.md L90](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/LESSONS_LEARNED.md#L90)

### Keep the missing filename and early-stop behavior as release checks

A healthy release can reach publication. Fast-gate and migration failures stop at different points and identify the failed stage.

The original npm chain returned 17 on a forced fast failure with only test:fast recorded. The six-of-seven run reached the checker, named 0007_queue_coordination.sql, returned 1 and recorded no publication. The all-applied control recorded application, verification and one publication request in order.

Expected behavior comes from package.json:31 orders the stages. scripts/check-remote-migrations.mjs:45 prints the pending names and returns failure. README.md:227 records the fast gate before remote D1.

Preserve the CLI diagnostic, failing status and fast-gate short circuit alongside the migration-set unit tests.

History comparison — no finding. November 26 demoscene-02 also observed healthy and stale migration receipts. The current controls additionally record which subprocess effects the enclosing npm command requested.

Evidence classification — retained, positive control.

[scripts/check-remote-migrations.mjs L45](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/scripts/check-remote-migrations.mjs#L45) [package.json L31](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/package.json#L31) [README.md L227](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/README.md#L227)

## Executed checks

**Baseline** — Replay exit 0. The pinned unit files passed 5/5. With all seven filename rows the deploy command exited 0 and recorded apply, verification and publication. A missing seventh row returned 1, named it and stopped. A fast gate returning 17 stopped before application.

```text
From the audit root run python3 evidence/public/demoscene/replay.py /tmp/sunrise-deploy-assess-ji4sx_xv/node_modules /tmp/yaketaudit-pjzszay6/source/node_modules. The script runs Vitest on the two selected files and runs npm run deploy in an isolated directory.
```

**Fault** — Vitest returned 0, 5/5 passed. npm returned 1 and the recorder showed publication before the failed verification.

```text
replay.py, order-fault-tests and order-fault-partial, with the publication and verification commands transposed
```

**Allowed** — Vitest returned 1, 4/5 passed. All three exec traces and process statuses matched the pin, including exit 17 when the fast gate failed.

```text
replay.py, permitted-spacing cases, with one additional shell space between npm and run in the fast-gate invocation
```

**Fault** — Vitest returned 0, 5/5 passed. The real CLI declared the partial fixture up to date, npm returned 0 and publication was requested.

```text
replay.py, omitted-last-file cases, with slice(0, -1) applied to the local filename list in the runtime helper
```

**Control** — Vitest returned 1 with the off-by-one fault. Both migration tests failed, including expected 0003_sync-runs.sql versus an empty list. The original runtime helper returned all 5 tests to green, exit 0.

```text
replay.py, shared-import-with-fault and shared-import-pinned, using the same example and property against the runtime module
```

**Allowed** — Vitest returned 0, 5/5 passed. Healthy and partial deploy traces and exits matched the pinned outcomes.

```text
replay.py, shared-import-linear-membership and linear-membership cases, replacing Set.has with Array.includes in the shared helper
```

## Invariant owner and independent checks

The deploy package script owns sequencing. A single migration-difference implementation imported by the Node CLI and the unit tests removes the possibility of the two copies drifting. The actual Wrangler response, CLI status, filename diagnostic and the order of external effects remain separate runtime contracts.

## Proposed pull requests

### Create · Test migration verification through the deploy command and share its migration helper

One release-owner change can connect the existing example and property to the runtime helper and replace the fragile command-prefix check with a local command trace. Require fast failure and missing schema to stop at their respective stages, healthy deployment to reach publication, and equivalent shell spacing to stay green. Preserve the intended remote DB/config arguments.

Only PR #3 is open in the frozen inventory. Its verified head c0f590bb54e221340886acd84d1e626b358f8cce changes only package.json to deduplicate test:full. Its description preserves test:fast and the deployment gate. The proposed scope is deployment behavior and its tests.

## Limits

- Wrangler application and publication were recorded local commands. The D1 query returned a controlled Wrangler-shaped listing. The fast gate supplied process status. No Cloudflare account, live migration, real publication or provider compatibility was exercised.
- The two original test files ran under a reduced Node Vitest configuration. The repo's jsdom setup imports @testing-library/jest-dom, which was unavailable in the local runner set. Full Vitest, Worker, Playwright, coverage and static verification were outside this sample.

## Tooling observation

Checking only the shell's final exit would mark both the healthy ordering and the premature publication fault as safe on a stale schema. Recording the side-effect request shows which process was reached before failure.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/README.md) | `0548a6013a851cce7a96c93d283c914294783c63` |
| [LESSONS_LEARNED.md](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/LESSONS_LEARNED.md) | `8c51e6f5234780d525ac50329cabd8546aa80064` |
| [package.json](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/package.json) | `e05fb77a415d3e56f89731a9208f72646c155ba4` |
| [package-lock.json](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/package-lock.json) | `9446d81bf80086f6fd9e463f0134b9b7e7c47e7e` |
| [vitest.unit.config.ts](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/vitest.unit.config.ts) | `7248f722b443c2e08d8290c656eb79bf93511694` |
| [vitest.worker.config.ts](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/vitest.worker.config.ts) | `a97108f38dc8b7bc2f49ea26b6b35d5b48da67eb` |
| [playwright.config.ts](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/playwright.config.ts) | `32efee116a67d004666773bb1815f3b91ff5e0dd` |
| [tests/setup/component.setup.ts](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/tests/setup/component.setup.ts) | `f149f27ae4bbd7cc4f6253570176a4fce144ef95` |
| [tests/unit/deploy-config.test.ts](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/tests/unit/deploy-config.test.ts) | `aca8e7b6e859ef1fa16032e84f98b5aa1f45faf5` |
| [tests/unit/pending-migrations.test.ts](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/tests/unit/pending-migrations.test.ts) | `b8e8ec95fa6a825e5eef2d57b63e3faa3e63f5d0` |
| [scripts/check-remote-migrations.mjs](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/scripts/check-remote-migrations.mjs) | `98733b54653d77e2b0509952555a5f734cad5e69` |
| [scripts/lib/pending-migrations.mjs](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/scripts/lib/pending-migrations.mjs) | `a65efb52f9b2251d7f7572f1c29a295dbd9b8561` |
| [src/lib/pending-migrations.ts](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/src/lib/pending-migrations.ts) | `7043fd50f2e3e5cef377e4ea398676853313c672` |
| [specs/queue_migration_checklist.md](https://github.com/adewale/demoscene/blob/fb67120832a75fb8457a0523fccda068ef8fc3bd/specs/queue_migration_checklist.md) | `7f324f562c8713c4782bc0a0f455badb05993846` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [observed.json](../evidence/demoscene/observed.json) | `cd0aec476a0706643ea629f9fe47206984d980f8de51e0d67303f5129c57162d` |
| [replay.py](../evidence/demoscene/replay.py) | `852691157a4154fd053b085c3419899c901849ad23f8dd44c1ad00a866f51c30` |

The GitHub snapshot returned no check-run records for the frozen commit.

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Add CI and a deploy gate, harden E2E and integration tests, honest coverage](https://github.com/adewale/demoscene/pull/1) | `tests/unit/deploy-config.test.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#3 Run unit and Worker tests once in the full verification command](https://github.com/adewale/demoscene/pull/3) | 1 |
