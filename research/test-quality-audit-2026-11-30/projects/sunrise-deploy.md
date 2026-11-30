# adewale/sunrise-deploy

The personal deployment's Runs page identifies the wrong dead-letter queue. Both selected native tests passed while the page and its JSON named sunrise-github-dlq. The fork's consumer is configured to send failed messages to sunrise-deploy-github-dlq. A separate native assertion correctly rejected a false queue data-source label.

Frozen default branch `main` at [`b7e6f06081e7`](https://github.com/adewale/sunrise-deploy/tree/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f).

## Reviewed scope

The frozen tree has 389 file entries and nine Vitest test files. README.md:12 identifies adewale/sunrise as the canonical application and README.md:15 assigns this instance to the maintainer. I sampled the instance-specific handoff from Wrangler's queue declaration to GET /runs and its D1 fallback, reading the configuration, request handler, renderer, fixtures and adjacent queue tests. I executed two native cases across the HTML and JSON route suites, plus a separate offline request witness. Scanner, queue delivery, browser and provider behavior were outside this sample.

**Runs HTML and JSON route tests** — npm test -- test/app.test.ts test/contract.test.ts -t 'shows richer runs operations|returns stable runs props'. package.json:8 invokes Vitest and vitest.config.ts:4 selects Node.

On pinned sources, Node 24.22.3 and lockfile-matched Vitest 4.1.5 passed both selected cases. The filter excluded 24 other cases in those files. The frozen GitHub evidence contains no exact-SHA Actions run or recent main Actions run for the suite.

**Worker build and upgrade verification** — docs/agent-upgrade-contract.md:67 calls for local npm run verify, which generates binding types, typechecks and runs Vitest at package.json:11. package.json:12 defines build as a typecheck.

Workers Builds: sunrise-deploy succeeded on the exact SHA on 2026-05-04, run 74184941218. Its captured metadata supplies no executed command or test results. The full upgrade verification command was outside local execution.

## Findings and retained proof

### Runs displays the template dead-letter queue for the maintainer's instance

When Runs identifies the dead-letter queue, its name should match the consumer assigned to this deployment. The name is available without broker credential or depth information.

The clean route returned HTTP 200 for HTML and JSON. With the committed vars and zero outbound requests, queue.dlq and the visible DLQ value both read sunrise-github-dlq, while the manifest selects sunrise-deploy-github-dlq. src/app.ts:212 constructs the template name and src/app.ts:245 returns it on the D1 path. app/pages/Runs.tsx:8 renders that value. test/app.test.ts:217 expects the template literal with a bare test environment, and test/contract.test.ts:36 checks counts and source. Both existing cases passed. The independent manifest-backed request failed on both comparisons. Supplying the chosen name to the route in scratch made both pass for the committed name and a permitted rename.

Expected behavior comes from wrangler.jsonc:10 binds GITHUB_QUEUE to sunrise-deploy-github and wrangler.jsonc:11 assigns its dead_letter_queue. docs/deploy.md:70 identifies the fork's checked-in resource names as the deployment choices. specs/sunrise-github-dashboard-spec.md:477 assigns queue health to Runs.

Use the deployment's selected resource name in the route props even when broker metrics are unavailable. Exercise the public response and displayed DLQ against the consumer binding. Preserve coverage for the template default when the fixture actually represents that default.

History comparison — unmatched in reviewed history. November 23 closed, unmerged PR #1 proposed README guidance about the in-memory D1 double. November 26 sunrise-deploy-01 through -04 concerned refresh reconciliation, queue identity, repeated delivery and the Workers Build receipt. The November 29 sections on the missing invitation and acknowledged pending change cover scanner and consumer state. Those reviews did not compare the instance's configured queue name with the Runs display.

Evidence classification — witnessed, product behavior, missed fault.

[specs/sunrise-github-dashboard-spec.md L477](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/specs/sunrise-github-dashboard-spec.md#L477) [test/contract.test.ts L36](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/contract.test.ts#L36) [app/pages/Runs.tsx L8](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/app/pages/Runs.tsx#L8) [test/app.test.ts L217](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/app.test.ts#L217) [docs/deploy.md L70](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/docs/deploy.md#L70) [wrangler.jsonc L10](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/wrangler.jsonc#L10) [wrangler.jsonc L11](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/wrangler.jsonc#L11) [src/app.ts L212](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/app.ts#L212) [src/app.ts L245](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/app.ts#L245)

### The JSON route test detects a false source for fallback queue counts

Runs attributes queue counts read from D1 to D1 when broker credentials are absent.

Changing only the early return at src/app.ts:245 to label the same counts cloudflare produced a native failure at test/contract.test.ts:36, showing expected d1 and received cloudflare. The selected HTML case still passed. Both selected cases passed again with the source restored and the scratch name correction in place.

Expected behavior comes from src/app.ts:209 obtains counts from the database. The fixture at test/contract.test.ts:31 supplies only DB, and test/contract.test.ts:36 checks source alongside pending and failed counts.

Keep the JSON source assertion alongside the instance-name regression. It detects a different diagnostic error.

History comparison — no finding. The earlier queue findings on November 26 and November 29 addressed persistence and processing rather than this response field.

Evidence classification — witnessed, positive control.

[test/contract.test.ts L36](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/contract.test.ts#L36) [test/contract.test.ts L31](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/contract.test.ts#L31) [src/app.ts L245](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/app.ts#L245) [src/app.ts L209](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/app.ts#L209)

## Executed checks

**Baseline** — Exit 0. Two selected cases passed and 24 were filtered out. The cached dependency installation's package-lock.json matched the pinned lockfile.

```text
From evidence/public/sunrise-deploy run python3 replay.py. Its native baseline invokes npm test -- test/app.test.ts test/contract.test.ts -t 'shows richer runs operations|returns stable runs props' in a temporary copy of pinned sources with privately copied cached dependencies.
```

**Baseline** — Exit 1. GET /runs returned 200 in both formats. Expected sunrise-deploy-github-dlq. Received sunrise-github-dlq in JSON and the visible HTML stat, source d1, zero outbound requests.

```text
python3 replay.py, section 'pinned route versus configured queue', runs npm test -- test/runs-queue.test.ts using the retained runs-queue.test.ts and unmodified route and manifest.
```

**Fault** — Exit 1. The JSON test failed on source at test/contract.test.ts:36. The HTML case passed.

```text
python3 replay.py, section 'source-label fault: native runs tests', changes only the D1 fallback's source tag to cloudflare in scratch and repeats the same two native cases.
```

**Control** — Exit 0. The same witness passed both JSON and visible HTML comparisons with sunrise-deploy-github-dlq.

```text
python3 replay.py, section 'scratch correction: configured instance', runs npm test -- test/runs-queue.test.ts after passing the selected consumer's name through GITHUB_QUEUE_DLQ_NAME and reading it while constructing Runs props.
```

**Allowed** — The witness accepted sunrise-local-recovery in both outputs, exit 0. Both native cases also passed, exit 0.

```text
python3 replay.py, sections 'scratch correction: permitted rename' and 'scratch correction: native runs tests', selects sunrise-local-recovery for the consumer and runtime name and reruns the route witness and native cases.
```

## Invariant owner and independent checks

The deployer selects resource names in the fork's Wrangler configuration. Project the consumer's selected dead-letter queue into the runtime metadata used to construct Runs props once. Keep the independent manifest-to-response check across packaging and the existing fallback-source assertion. Cloudflare provisioning and queue delivery have separate owners and were outside the witness.

## Proposed pull requests

### Defer · Verify the configured dead-letter queue on Runs during the next Sunrise upgrade

The shared route and native suite belong to adewale/sunrise. During the fork's next upstream sync, preserve its queue configuration and check the name in JSON and HTML without broker credentials. If the imported route still carries the template label, route the shared correction upstream and consume it here. The instance acceptance check should also pass after a supported rename.

The frozen open-PR inventory for sunrise-deploy is empty. Closed, unmerged #1 proposed a README note about the fork's SQL double and upgrade history. It did not change the Runs route or queue configuration.

## Limits

- The route used the repository's in-memory D1 fixture for a valid session and fallback counts. It exercised no live Worker, D1 service, Cloudflare queue, credentialed broker metrics, deployment or browser.
- The audit did not run the full npm run verify or Vitest suite. The current implementation or fix status in canonical adewale/sunrise is outside this single-repository revision.

## Tooling observation

For an instance repository, the project's ownership map and one configured resource can guide selection more precisely than the host's fork flag. Following the named queue from the Wrangler consumer to a visible route field exposed a mismatch despite two green route checks.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/README.md) | `9670f76b934a147bf55d7ee509423cce53d0bcf3` |
| [docs/agent-upgrade-contract.md](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/docs/agent-upgrade-contract.md) | `98218a1c33c69c516d1c8dfea066fc476cc3406b` |
| [docs/deploy.md](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/docs/deploy.md) | `cd1540c845fcf70fdc9fbe3387cfc07433839cb9` |
| [sunrise.version.json](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/sunrise.version.json) | `8c0e09b3dc8c1d94ae7f27e7a66e0f25a9d62745` |
| [specs/sunrise-github-dashboard-spec.md](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/specs/sunrise-github-dashboard-spec.md) | `5e35e26d5c211fd51aa7dc043e313c9af2e2f6bb` |
| [wrangler.jsonc](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/wrangler.jsonc) | `1888db9a1f81fc228c85a2f07341cee5f0fd42e1` |
| [package.json](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/package.json) | `a816e5e0e96fced6b4bc895ee66f68e4b688ad14` |
| [package-lock.json](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/package-lock.json) | `345f5ccb272f9401e4750f6af67e02d88ee9f550` |
| [tsconfig.json](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/tsconfig.json) | `ef4ebcf84073efdd753a30d809b731017372e3b5` |
| [vitest.config.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/vitest.config.ts) | `d09e4d203190dd20c4eee9be2ef1086cc36db05d` |
| [src/app.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/app.ts) | `d1c3ae175a11b09f216bb74d6ded8fa1984b1e29` |
| [src/db.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/db.ts) | `9c4b32cdd9ea94c3cf6b80b11fe66b7ace806e36` |
| [src/env.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/env.ts) | `5d1ee653b655970eef3ce9cf8fcd7dfc92d684a3` |
| [src/index.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/index.ts) | `1d9173c484ba5868b789d11b7d8c3abbb86404e2` |
| [src/version.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/src/version.ts) | `667d1e465fff98b3bd8d6d1ea61fef7af211c0cb` |
| [app/pages/Runs.tsx](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/app/pages/Runs.tsx) | `c2c37ca04ba6e36fc4a1950781f2fc503ae5336b` |
| [app/pages/_shared.tsx](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/app/pages/_shared.tsx) | `aa3f24a564d9f43091db9946158da575a587fb85` |
| [test/app.test.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/app.test.ts) | `33cc14d2301cc646e31d318614e954d24164a35c` |
| [test/contract.test.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/contract.test.ts) | `eb0b9d3796f90473dd2c1e10e0cfeb5fdf2c9bc4` |
| [test/memory-db.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/memory-db.ts) | `90b347d32cdb9209b82f74aba90015410dee1044` |
| [test/queue.test.ts](https://github.com/adewale/sunrise-deploy/blob/b7e6f06081e7f103ce869d7b0bc693f5af9fe67f/test/queue.test.ts) | `25b84de2e4345555ca112d7f44ef80bdd7f7fa2d` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [receipt.txt](../evidence/sunrise-deploy/receipt.txt) | `bb3c652cec26a8e343fdec1443b07a920585b44d50f60614eead549121043c6c` |
| [replay.py](../evidence/sunrise-deploy/replay.py) | `0899e90b640646ec76e39472a580cb4d3a4c7bad21d5000dead1157b515513ce` |
| [runs-queue.test.ts](../evidence/sunrise-deploy/runs-queue.test.ts) | `ee46b3b6a7e87ebc27a8ede372a1b9c10d9f3ac44773ef4193e52b69387e5273` |

1 check-run records share the frozen commit. The recent Actions sample contains no independent default-branch run at that commit.
