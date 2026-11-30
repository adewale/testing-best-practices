# adewale/bobbin

Bobbin’s generated rollback script reported success with two of three tables empty after an early import failed. Its five native Node tooling tests pass on the frozen code. The restore-order test detects reversed dependencies and accepts a different valid order, but it also passes when the first exported parent disappears from the plan.

Frozen default branch `main` at [`3b0f843999d1`](https://github.com/adewale/bobbin/tree/3b0f843999d1a0c1b6c932995e00106fe42eded2).

## Reviewed scope

The complete Git tree contains 344 blobs and 112 files named *.test.ts, *.test.tsx or *.spec.ts (104 under src, five under e2e, two under scripts and one under test). This review selected the rollback exporter because one generated artifact directs every table import. It examined the Node helper assertions, their production caller and the generated shell script’s behavior with a failed import. The broad Workers, scale, corpus and browser suites were outside the local sample.

**Node tooling tests** — npm run test:real -- scripts/pipeline-tooling.test.ts. The push-to-main and pull-request test job runs npm run test:real at .github/workflows/ci.yml:35. vitest.node.config.ts:10 enrolls scripts/**/*.test.ts and vitest.config.ts:43 excludes scripts from the default Workers project.

The exact-SHA test job 127278513160 succeeded on November 5. The latest main push CI run in the frozen data was the same revision, run 42037259278. Locally, Vitest 4.1.11 ran all five tests in the selected file successfully.

**Generated rollback bundle** — npm run snapshot:rollback followed by /bin/sh restore.sh in the generated bundle directory. package.json:28 defines the exporter. The CI job at .github/workflows/ci.yml:24 runs typecheck, Workers, scale, Node and browser steps. The sampled Node file calls the restore-order helper directly.

Local controls executed Bobbin’s unmodified exporter and generated shell with SQLite-backed local command doubles for the D1 operations. The native shell status and restored row counts were observed. A provider-backed rollback run was outside scope.

## Findings and retained proof

### A later successful import masks an incomplete rollback

A failed table import must reach the caller of restore.sh. A zero exit represents a completed restore of the exported tables.

scripts/export-rollback-bundle.mjs:191 obtains the restore order. At scripts/export-rollback-bundle.mjs:194 it emits independent commands, joins them with newlines, and writes them at scripts/export-rollback-bundle.mjs:222. On clean inputs the generated script exited 0 and SQLite contained an episode, its chunk and a topic. With only episodes.sql moved aside, the first command failed to open it, the second failed its foreign key and the final topic import succeeded. /bin/sh returned 0 with row counts 0, 0 and 1. Moving only the final topics.sql produced exit 1, isolating the effect of the last command.

Expected behavior comes from README.md:151 and README.md:152 promise table-level data exports and a dependency-safe restore script. docs/correct-by-construction-pipeline-spec.md:299 specifies restorable SQL files. scripts/export-rollback-bundle.mjs:214 directs the operator to import the exported files in manifest order. The fixture’s chunk-to-episode dependency also appears at migrations/0001_initial_schema.sql:31.

Make the generated restore script return failure when an import fails, and stop before dependent imports. Run the generated artifact in a local failure regression and check the process result alongside restored rows.

History comparison — related mechanism — November 26 bobbin-01 and November 29’s “Witnessed — a rejected dead-letter handoff still acknowledges the original” concerned a lost downstream failure in the queue consumer. This observation concerns a generated shell script whose final command replaces the status of an earlier table import. The November 27 larger-suite replay lists no Bobbin repair.

Evidence classification — witnessed, product behavior.

[docs/correct-by-construction-pipeline-spec.md L299](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/docs/correct-by-construction-pipeline-spec.md#L299) [migrations/0001_initial_schema.sql L31](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/migrations/0001_initial_schema.sql#L31) [scripts/export-rollback-bundle.mjs L214](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs#L214) [scripts/export-rollback-bundle.mjs L191](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs#L191) [scripts/export-rollback-bundle.mjs L194](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs#L194) [scripts/export-rollback-bundle.mjs L222](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs#L222) [README.md L151](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/README.md#L151) [README.md L152](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/README.md#L152)

### The parent-order test accepts a plan that omits a parent table

Every exported table must occur exactly once, and each included parent must precede its children. Independent parents may trade places.

scripts/pipeline-tooling.test.ts:47 checks three pairs with indexOf and toBeLessThan. On the clean graph the pinned helper returned episodes, chunks, topics, chunk_topics. In an isolated copy, returning ordered.slice(1) after the length check at scripts/export-rollback-bundle.mjs:147 omitted episodes. Its index was -1, so all three comparisons and all five native tests still passed. An independent multiset comparison against the four input names failed. Reversing the entire result instead made the original test fail at line 47. Reversing just the tie-break between ready tables kept both checks green.

Expected behavior comes from README.md:152 describes the manifest and dependency-safe script. scripts/export-rollback-bundle.mjs:188 records each exported table, and scripts/export-rollback-bundle.mjs:192 generates the imports from the returned plan. The native test supplies four distinct input table names at scripts/pipeline-tooling.test.ts:38.

Retain the three dependency-order assertions. Also compare the returned table names with the complete input as an unordered multiset. This catches an omission or duplicate without fixing the order between unrelated tables.

History comparison — unmatched in reviewed history — November 26 bobbin-01 through bobbin-04 covered queue handoff, search ranking, stored document structure and corpus-link provenance. The November 29 review examined stale enrichment and dead-letter handoff. Neither examined a missing parent satisfying an index comparison.

Evidence classification — witnessed, missed fault.

[scripts/export-rollback-bundle.mjs L188](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs#L188) [scripts/export-rollback-bundle.mjs L192](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs#L192) [scripts/export-rollback-bundle.mjs L147](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs#L147) [scripts/pipeline-tooling.test.ts L38](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/pipeline-tooling.test.ts#L38) [scripts/pipeline-tooling.test.ts L47](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/pipeline-tooling.test.ts#L47) [README.md L152](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/README.md#L152)

## Executed checks

**Baseline** — Vitest exited 0 with all five cases passing. The independent membership and precedence witness also exited 0.

```text
From the audit root, python3 evidence/public/bobbin/native.py baseline. Runs npm run test:real -- scripts/pipeline-tooling.test.ts in a private scratch copy.
```

**Fault** — The scratch-only return of ordered.slice(1) removed episodes. All five native cases passed, exit 0. The independent membership check reported the missing table and exited 1, the overall replay exit.

```text
python3 evidence/public/bobbin/native.py omit-first
```

**Control** — Reversing the complete result made the native order test fail at line 47 with “expected 3 to be less than 2”. Vitest and the independent witness each exited 1.

```text
python3 evidence/public/bobbin/native.py reverse-edges
```

**Allowed** — Reversing the tie-break among ready tables yielded topics, episodes, chunks, chunk_topics. Both the five native tests and the independent witness exited 0.

```text
python3 evidence/public/bobbin/native.py alternate-order
```

**Baseline** — Exporter, generated shell and witness each exited 0. The fresh SQLite destination had one row in each of episodes, chunks and topics.

```text
python3 evidence/public/bobbin/restore.py baseline. Runs npm run snapshot:rollback with a local three-table fixture and /bin/sh restore.sh in the resulting directory.
```

**Fault** — Exporter exited 0. After holding out episodes.sql, episodes and chunks imports failed, then topics succeeded. The generated shell returned 0 with rows 0/0/1. The independent witness exited 1.

```text
python3 evidence/public/bobbin/restore.py missing-early-file
```

**Control** — Exporter exited 0. With only topics.sql held out, the generated shell returned 1 and the fresh destination had rows 1/1/0. The witness exited 0.

```text
python3 evidence/public/bobbin/restore.py missing-final-file
```

## Invariant owner and independent checks

buildRestoreOrder is the single owner of table ordering. It derives dependency counts from the export inventory, and scripts/export-rollback-bundle.mjs:147 rejects an incomplete topological traversal. The same plan feeds the manifest and generated script. Check the plan’s membership at its public return boundary. A valid plan can still meet a missing file or a database error, so retain an independent process-and-data check at restore time.

## Proposed pull requests

### Create · Propagate rollback import failures and verify complete restore plans

The rollback exporter owns both the generated artifact and its plan. Require the script to return nonzero on an early import failure, prove a clean fixture restores all rows, and extend the existing order case to cover every exported table once while allowing both legal parent orders.

The verified complete file lists show that #11 changes enrichment versioning, finalization tests and ingest, while #14 changes action versions in .github/workflows/ci.yml. Neither includes the exporter or its tooling tests.

## Limits

- Local Vitest used Node 24.22.3 and the locked Vitest 4.1.11. Four copied transitive or type packages differed from the lockfile, as listed in the native receipts. CI uses Node 22. Only the selected five-case file ran locally.
- The shell controls used a three-table SQLite fixture and a limited local Wrangler command double. They establish generated shell behavior and concrete fixture row counts. Real D1 export/import, full-schema restoration and the remote path were unrun.

## Tooling observation

The missing-parent control suggests a precise audit example for ordering tests. An absent value has index -1 and can satisfy a parent-before-child assertion. Check complete membership before precedence, then permit a second valid ordering to guard against overspecifying the result.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/.github/workflows/ci.yml) | `ffc55eadd63064da7032a652207800a1dab3db71` |
| [README.md](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/README.md) | `f2922dd1539f0275012aceccf32deee7bb95004a` |
| [docs/correct-by-construction-pipeline-spec.md](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/docs/correct-by-construction-pipeline-spec.md) | `23ea63d0e924a8be126fb251a5c7d9ab4e811c51` |
| [migrations/0001_initial_schema.sql](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/migrations/0001_initial_schema.sql) | `df6973e85e856cd248d6cc03823c40eeb61e5822` |
| [package.json](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/package.json) | `3118c97060cb66f0525a1f99e7ea1544ade88ce1` |
| [package-lock.json](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/package-lock.json) | `3c688a5b75d1c1ab64411e21e2f16a161e17e642` |
| [scripts/audit-invariant-metrics.mjs](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/audit-invariant-metrics.mjs) | `8666a84562ccf5c1857209c9f72af2b5ce29a8c0` |
| [scripts/characterize-pipeline.mjs](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/characterize-pipeline.mjs) | `22e97e5e78942d0f59bc904c977a476a2975f5ca` |
| [scripts/compare-pipeline-baselines.mjs](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/compare-pipeline-baselines.mjs) | `6e9c45ca7cf1474878ceb058344dc09860c87342` |
| [scripts/export-rollback-bundle.mjs](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/export-rollback-bundle.mjs) | `6ee22f51d132126902b59aa7ee5079bb5f106104` |
| [scripts/pipeline-tooling.test.ts](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/scripts/pipeline-tooling.test.ts) | `5554fbf344c0ebf4a61f9374baf7f532de1a047b` |
| [vitest.config.ts](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/vitest.config.ts) | `ab3b5d03fa84f5c1f061dcbf6fd9ed28ed7564d2` |
| [vitest.node.config.ts](https://github.com/adewale/bobbin/blob/3b0f843999d1a0c1b6c932995e00106fe42eded2/vitest.node.config.ts) | `05ef734c90eadaac7f4f23645521204c96add094` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [native-allowed.txt](../evidence/bobbin/native-allowed.txt) | `f0124a77a05ea056c914c5f2b906dc2169f3c70270105a4f63534e8401475e07` |
| [native-baseline.txt](../evidence/bobbin/native-baseline.txt) | `700d5cc9d58ab57018c855586e4299cacc65d1285024d6400b7b3fd0ec059978` |
| [native-fault.txt](../evidence/bobbin/native-fault.txt) | `295bb8e4ee635d9372b68b39f3df859798bf8d43fc75cdf3e3c81fafa6411066` |
| [native-precedence.txt](../evidence/bobbin/native-precedence.txt) | `b40547ad926aad8154dbcc73bda0b49d2690b093ae0d22acc04c6b2ef8a8e199` |
| [native.py](../evidence/bobbin/native.py) | `ad4093305099dcf35a5d93f060063b8cbf12b6febdcec9c86767ebc69b9b901c` |
| [restore-baseline.txt](../evidence/bobbin/restore-baseline.txt) | `08ac04da6bdc3f8c721695fecfa5836629daecfb3b6e486abd6912072ec65927` |
| [restore-fault.txt](../evidence/bobbin/restore-fault.txt) | `fff515fbe795fb9d3347b24721411aabcdfee73dd811af6bb25bcfdd243c2680` |
| [restore-final-file.txt](../evidence/bobbin/restore-final-file.txt) | `019e9a985c01df5bd971f52f8004a8c8ee7d403013390354173b8d34c3f04d45` |
| [restore.py](../evidence/bobbin/restore.py) | `c91f7abd28d15573c9748b5cfb6633fd0cbc8cbfce382651f3487fcd94deacaf` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact - Update #1731939181](https://github.com/adewale/bobbin/actions/runs/45766807344) | dynamic | success |
| [github_actions in /. - Update #1731939100](https://github.com/adewale/bobbin/actions/runs/45766802279) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact - Update #1715917119](https://github.com/adewale/bobbin/actions/runs/44470674647) | dynamic | success |
| [github_actions in /. - Update #1715917018](https://github.com/adewale/bobbin/actions/runs/44470669462) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-node, actions/upload-artifact - Update #1697709636](https://github.com/adewale/bobbin/actions/runs/43166958951) | dynamic | success |
| [github_actions in /. - Update #1697709526](https://github.com/adewale/bobbin/actions/runs/43166956449) | dynamic | success |
| [github_actions in /. - Update #1683218794](https://github.com/adewale/bobbin/actions/runs/42037273461) | dynamic | success |
| [github_actions in /. - Update #1683218755](https://github.com/adewale/bobbin/actions/runs/42037271875) | dynamic | success |
| [CI](https://github.com/adewale/bobbin/actions/runs/42037259278) | push | success |
| [Action pinning](https://github.com/adewale/bobbin/actions/runs/42037259340) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#14 Bump the github-actions group with 3 updates](https://github.com/adewale/bobbin/pull/14) | 1 |
| [#11 Bump the enrichment version to 7 to re-enrich topics fused by the old tokenizer](https://github.com/adewale/bobbin/pull/11) | 3 |
