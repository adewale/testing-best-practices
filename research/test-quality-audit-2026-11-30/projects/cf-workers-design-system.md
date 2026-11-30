# adewale/cf-workers-design-system

The published calculator bundle includes the three resources named on the homepage. In a scratch rebuild, replacing its prompting guide with another working document passed all nine Worker tests and both published-schema checks. The existing alias test caught a different fault that served the wrong document at the right URL.

Frozen default branch `main` at [`f20d163e518b`](https://github.com/adewale/cf-workers-design-system/tree/f20d163e518be3b291c265fba5b13ab7bfc50c27).

## Reviewed scope

The complete tree has 35 files, one Node test file with nine cases, a verifier for two published JSON Schemas and two workflows. Read the full Worker suite and ran all nine cases plus both schema checks. Examined one of five task bundles and the canonical UTF-8 body for its prompting-guide alias. The other bundles, CSS rendering and the workflow action-pin policy received no fault trials.

**Built-site HTTP contracts in workerd** — npm run build, then npm test. The deploy job runs both on pushes to main and manual dispatches at .github/workflows/deploy.yml:32 and .github/workflows/deploy.yml:37. The manual contributor commands appear at README.md:330.

The 2026-11-05 main push at the frozen SHA passed the build and Worker test steps (run 42037232411, job 127278421389). The archived job log counts nine passed and zero skipped. The later Wrangler deployment step failed. The November 26 main-branch runs at this SHA were dependency maintenance. The fresh local clean run passed 9/9 with zero skips.

**Published manifest and agent-index schemas** — npm run validate:schemas selects both generated documents at scripts/validate-schemas.mjs:16. The deploy job runs it before deployment at .github/workflows/deploy.yml:42. The local npm run deploy script also invokes this check at package.json:11.

Both schema checks passed in the November 5 exact-SHA deploy job and in the clean local run. examples.json falls outside their declared targets.

## Findings and retained proof

### A calculator bundle can drop its documented prompting guide while every URL passes

An agent selecting the pricing-calculator task from /examples.json should discover the tokens, components and prompting guide that the site recommends for that task. Additional relevant guides may accompany them.

scripts/build-site.mjs:145 supplies this task's fetch list and scripts/build-site.mjs:236 emits it. test/worker.test.mjs:56 combines all task URLs in one set and test/worker.test.mjs:64 checks each response status. Substituting /templates.md for /prompting.md in this one bundle kept all four listed URLs at HTTP 200. npm test passed 9/9 and both schemas passed. A separate workerd reader found /prompting.md missing from the served bundle, although the URL itself still returned its correct canonical document. Adding /templates.md alongside the required guide also passed and preserved all three advertised choices. The pinned clean bundle was correct.

Expected behavior comes from index.html:414 describes /examples.json as task-oriented fetch bundles. index.html:434 lists all three calculator resources. README.md:124 names the component and prompting guides for calculator work, and README.md:127 points readers to the bundles. docs/PROMPTING.md:40 contains the calculator prompt.

Add a small membership assertion on the served pricing-calculator example for the three independently documented paths. Keep the existing HTTP status check for every advertised URL and the canonical document comparison. Leave room for additional relevant files and editorial changes.

History comparison — related mechanism. PR #2 introduced the advertised-route test and PR #1 incorporated it and the independent schema gate. November 26 cf-workers-design-system-02 found unvisited manifest installation and nested Markdown URLs returning 404. The present fault keeps every selected URL reachable and loses the association between a task and one document. The November 29 state review concerned Accept negotiation and the installation origin.

Evidence classification — witnessed, missed fault.

[scripts/build-site.mjs L145](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/scripts/build-site.mjs#L145) [scripts/build-site.mjs L236](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/scripts/build-site.mjs#L236) [test/worker.test.mjs L56](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/test/worker.test.mjs#L56) [test/worker.test.mjs L64](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/test/worker.test.mjs#L64) [docs/PROMPTING.md L40](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/docs/PROMPTING.md#L40) [index.html L414](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/index.html#L414) [index.html L434](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/index.html#L434) [README.md L124](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/README.md#L124) [README.md L127](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/README.md#L127)

### The canonical-body comparison catches a wrong guide served with status 200

The /prompting.md alias serves the maintained UTF-8 document declared in the public resource manifest.

test/worker.test.mjs:76 reads the independent canonical source while test/worker.test.mjs:79 compares the HTTP body. Redirecting /prompting.md to the existing /docs/TEMPLATES.md in a scratch copy preserved HTTP 200 and passed the advertised-route case. The canonical-body test alone failed with '/prompting.md does not serve /docs/PROMPTING.md'. Eight siblings passed. The separate reader confirmed the body mismatch.

Expected behavior comes from manifest.json:127 names /prompting.md and manifest.json:128 identifies /docs/PROMPTING.md as its canonical file. _redirects:14 implements that mapping. README.md:240 describes raw files at stable URLs.

Retain this comparison through the real Worker and Static Assets layer, including the per-route HTTP checks and the manual redirect setting at test/worker.test.mjs:31.

History comparison — no finding. PR #2 supplied the canonical-file test carried into merged PR #1. November 26 retained_good_tests already identified test/worker.test.mjs:71 as an independent delivery contract. This control reproduced the intended failure at the prompting-guide alias.

Evidence classification — retained, positive control.

[test/worker.test.mjs L76](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/test/worker.test.mjs#L76) [test/worker.test.mjs L79](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/test/worker.test.mjs#L79) [manifest.json L127](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/manifest.json#L127) [manifest.json L128](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/manifest.json#L128) [_redirects L14](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/_redirects#L14) [README.md L240](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/README.md#L240)

## Executed checks

**Baseline** — All four commands exited 0. Worker tests passed 9/9 with zero skipped. Both schemas passed. The served calculator example listed four HTTP 200 resources, including all three documented paths, and /prompting.md matched its canonical source.

```text
From evidence/public/cf-workers-design-system run python3 replay.py /tmp/cfds-audit-ejdqquw6/site/node_modules clean. In a fresh copy the script runs npm run build, npm test, npm run validate:schemas and node observe.mjs.
```

**Fault** — Build, all nine Worker cases and both schema checks exited 0. The independent observer exited 1, reporting missing ["/prompting.md"]. All four listed URLs returned 200 and the omitted guide remained available at its own URL.

```text
From evidence/public/cf-workers-design-system run python3 replay.py /tmp/cfds-audit-ejdqquw6/site/node_modules wrong-guide. Replace only the calculator row's /prompting.md with /templates.md and rebuild.
```

**Allowed** — All four commands exited 0. The calculator bundle published five HTTP 200 paths, including the existing three documented resources and the supplementary template. Nine Worker cases and both schema checks passed.

```text
From evidence/public/cf-workers-design-system run python3 replay.py /tmp/cfds-audit-ejdqquw6/site/node_modules extra-guide. Append /templates.md to the calculator fetch list. docs/TEMPLATES.md:24 contains a pricing calculator template.
```

**Control** — Build and schemas exited 0. npm test exited 1 with eight passed and one failed, naming the wrong canonical body. The independent observer exited 1 with promptingStatus 200 and matchesSource false.

```text
From evidence/public/cf-workers-design-system run python3 replay.py /tmp/cfds-audit-ejdqquw6/site/node_modules wrong-alias. Change only the destination of the /prompting.md static rewrite to /docs/TEMPLATES.md and rebuild.
```

**Control** — Exit 0. Verified the frozen commit, passing build, Worker and schema steps, and failure at the subsequent Deploy with Wrangler step.

```text
gh api repos/adewale/cf-workers-design-system/actions/jobs/127278421389, selecting head_sha and step conclusions
```

## Invariant owner and independent checks

The static builder owns the task-to-file association in scripts/build-site.mjs:132 and serializes it into examples.json at scripts/build-site.mjs:236. A single reviewed calculator resource list could drive both the homepage and machine-readable recommendations if the publisher chooses to generate them together. A route registry alone would still accept /templates.md as a valid substitution. Keep an independently expected calculator example and the real HTTP and source-body checks for deployment wiring.

## Proposed pull requests

### Create · Check the calculator bundle against the published task guide

Extend the existing built-site Worker test file with a focused check on the served pricing-calculator row. It should reject losing /prompting.md even when every listed file answers 200, and accept adding the calculator template. Keep the existing canonical-body assertion for alias rewrites.

Open PR #4 at verified head 90bed12f3d335a3dad5a0b3d68eb590f5b0db734 updates checkout and setup-node pins. Its complete one-file scope is .github/workflows/deploy.yml. The proposed Worker assertion has a separate owner.

## Limits

- Local runs used Node 24.22.3 while the hosted workflow selected Node 22. Each trial copied the cached dependency tree and checked the installed Wrangler 4.83.0, workerd 1.20260415.1, Miniflare 4.20260415.0 and Ajv 8.20.0 versions against the pinned lockfile.
- The semantic membership check covers one of the five published task bundles. Release deployment, visual design and remote consumers were outside this sample.

## Tooling observation

A served URL can be correct in isolation and wrong for its enclosing example. Preserving each task ID through an audit probe distinguishes lost task membership from broken routing even when every fetched status is 200.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/README.md) | `ab442444114e244d27aa7e1434f90bc606a86535` |
| [index.html](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/index.html) | `468dd47c72739233f81bfb99eb1eebff23cbb3c1` |
| [site.md](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/site.md) | `6fe9e47de9c493a193aea997f9d26c9a72314ac1` |
| [llms.txt](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/llms.txt) | `54b337c4e17343180e23100ddaa3437f5405815a` |
| [manifest.json](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/manifest.json) | `3afa9a956cfc3140fa8f3cb127998f51d3138d38` |
| [docs/COMPONENTS.md](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/docs/COMPONENTS.md) | `994ea3297dbff1a7e7523b7137b893faff7adc1a` |
| [docs/PROMPTING.md](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/docs/PROMPTING.md) | `9268369ec55c1727b4a28ac23df18decef3f9a36` |
| [docs/TEMPLATES.md](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/docs/TEMPLATES.md) | `869f29a7e4d6b12348b9fc40975425f82da76e42` |
| [scripts/build-site.mjs](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/scripts/build-site.mjs) | `ff781027656ed899c8c2cd7acbcbde5d4f96dc63` |
| [src/worker.js](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/src/worker.js) | `e7df78271e02fd5570e86a49a825ae79fdfec1ea` |
| [wrangler.json](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/wrangler.json) | `003103abde9d49a5bb490cf6327233e1bbb0bf55` |
| [_headers](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/_headers) | `ab760346de69fbdc39142be8e5b1ea631da638d6` |
| [_redirects](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/_redirects) | `c3f38460ce2e42af136791133524c25e9c775c0a` |
| [test/worker.test.mjs](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/test/worker.test.mjs) | `0a70304d806d1efb25257d71c26f4b71866a4002` |
| [scripts/validate-schemas.mjs](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/scripts/validate-schemas.mjs) | `449f7688e7405e1b39a56568f7b9cdeaaff36210` |
| [schema/manifest.schema.json](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/schema/manifest.schema.json) | `b92d52f6d27de975ae01b55735c53a4b44d81f84` |
| [schema/agent-index.schema.json](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/schema/agent-index.schema.json) | `27bd75a69e6f720f72a579eb19ac88fec2e36ec0` |
| [site.config.json](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/site.config.json) | `ab4a98d5423904b387bba0c3dfe480ea7f31befe` |
| [package.json](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/package.json) | `e236286ba2bccdb595baf587c1b2cf06abd588e9` |
| [package-lock.json](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/package-lock.json) | `8054dbb49ad0d3089bddaedb0f0e0ca0089670ba` |
| [.github/workflows/deploy.yml](https://github.com/adewale/cf-workers-design-system/blob/f20d163e518be3b291c265fba5b13ab7bfc50c27/.github/workflows/deploy.yml) | `8ff2ab8c245926a07c7e0276f1b0a1c3a17577fa` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [clean.log](../evidence/cf-workers-design-system/clean.log) | `a9959d1043c9ed5ffa6b4938e399fd362d5dc462eb010dd1150774cb0d2cfe36` |
| [extra-guide.log](../evidence/cf-workers-design-system/extra-guide.log) | `02ec9e1e15057fee0561f9d182594265f4d1d2196bff63cde834e6144ccd3789` |
| [hosted-steps.json](../evidence/cf-workers-design-system/hosted-steps.json) | `9d2a751a91d53319655388fce60525729ea31489dc1e1a9015ceab9b438fe6c4` |
| [observe.mjs](../evidence/cf-workers-design-system/observe.mjs) | `1e629b931708fca097743763c3ae66f50f1452a332df49a8c61512ae7b626dbc` |
| [replay.py](../evidence/cf-workers-design-system/replay.py) | `8f458067deefc1625e95c02cc35359faa1002a61090f245d8fa1c9fac61daf6a` |
| [wrong-alias.log](../evidence/cf-workers-design-system/wrong-alias.log) | `a02b12fe7bc7712a91c7f107b8017ee12236802f3f9af0015c6d0c951978ed56` |
| [wrong-guide.log](../evidence/cf-workers-design-system/wrong-guide.log) | `e33d8435acb7d7d27b34f405f896ffd55046c5df018c54a09f0f4ab790d9155b` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node - Update #1731766565](https://github.com/adewale/cf-workers-design-system/actions/runs/45754996972) | dynamic | success |
| [github_actions in /. - Update #1731766496](https://github.com/adewale/cf-workers-design-system/actions/runs/45754994778) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node - Update #1715751487](https://github.com/adewale/cf-workers-design-system/actions/runs/44458085718) | dynamic | success |
| [github_actions in /. - Update #1715751394](https://github.com/adewale/cf-workers-design-system/actions/runs/44458083483) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node - Update #1697478924](https://github.com/adewale/cf-workers-design-system/actions/runs/43154573488) | dynamic | success |
| [github_actions in /. - Update #1697478823](https://github.com/adewale/cf-workers-design-system/actions/runs/43154569485) | dynamic | success |
| [github_actions in /. - Update #1683218551](https://github.com/adewale/cf-workers-design-system/actions/runs/42037243214) | dynamic | success |
| [github_actions in /. - Update #1683218566](https://github.com/adewale/cf-workers-design-system/actions/runs/42037244241) | dynamic | success |
| [Deploy Site](https://github.com/adewale/cf-workers-design-system/actions/runs/42037232411) | push | failure |
| [Action pinning](https://github.com/adewale/cf-workers-design-system/actions/runs/42037232473) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#1 Validate built documents against their schemas and test the built site in workerd, gating deploy on both](https://github.com/adewale/cf-workers-design-system/pull/1) | `test/worker.test.mjs` |
| [#2 Test audit: test the built site through the real Worker in workerd](https://github.com/adewale/cf-workers-design-system/pull/2) | `test/worker.test.mjs` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#4 Bump the github-actions group with 2 updates](https://github.com/adewale/cf-workers-design-system/pull/4) | 1 |
