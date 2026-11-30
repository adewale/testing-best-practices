# adewale/planet_cf

An RSS post one second older than the configured 30-day cutoff survived the Worker’s retention query on migrated SQLite. The existing six retention tests pass. Their real-engine case detects a broken per-feed cap and accepts an equivalent SQL rewrite. A scratch change that compared timestamps chronologically passed both cutoff formats and all six existing tests.

Frozen default branch `main` at [`13ca54a7b570`](https://github.com/adewale/planet_cf/tree/13ca54a7b5702927cdadd9f4791bb9b4cea8544c).

## Reviewed scope

The frozen tree has 268 blobs and 62 test entry files: 45 Python unit modules, six integration modules, eight E2E modules, one Vitest file and two standalone compatibility scripts. The sample followed scheduled cleanup from RSS publication-date ingestion to the retained database rows and vector deletion requests. All six cases in tests/unit/test_retention_policy.py were read and rerun. The full suite, other SQL consumers and deployment were outside this local sample.

**Python unit and integration** — Check / check on main pushes and pull requests runs uv run pytest tests/unit tests/integration -v --tb=short --cov=src --cov-report=xml --cov-fail-under=80 (.github/workflows/check.yml:59). The focused local selection was the complete retention module.

Exact-SHA Check run 42037765776, job 127280273778, succeeded November 5. The archived job log has the named real-SQLite retention test at line 1098 and 1,422 passing tests at line 1865. Six retention tests passed locally.

**Deployed Cloudflare HTTP and browser tests** — E2E Tests runs by dispatch or path-filtered main push. Credentials gate the HTTP and browser pytest steps at .github/workflows/e2e.yml:65 and .github/workflows/e2e.yml:105.

No exact-SHA E2E run in the frozen receipts. The latest recorded main E2E was run 38185420601 on f838b1cf644e0658fa8d1fa8549b5ba9b2183c87, October 11. Both jobs concluded success after skipping their respective pytest steps. No deployed retention execution was observed.

## Findings and retained proof

### A dated RSS entry can survive past the retention cutoff

With the per-feed cap out of reach, remove entries strictly older than RETENTION_DAYS, keep entries exactly at or after the cutoff, and send the deleted IDs for vector cleanup.

src/content_processor.py:145 emits an ISO timestamp with T. src/main.py:1212 stores it, while src/main.py:2140 builds a space-separated cutoff and src/main.py:2163 compares the text values. Four parsed RSS entries reached _upsert_entry and the production cleanup on migrated SQLite. The previous-day entry was removed. The 11:59:59 entry survived beside the expected 12:00:00 and 12:00:01 survivors. Only the previous-day vector ID was requested. Reformatting the same stored instants with SQLite datetime() made the pinned query select both expired rows. The existing fixture at tests/unit/test_retention_policy.py:141 uses 1–3 or 60 days against a 30-day cutoff and passed unchanged.

Expected behavior comes from docs/SPEC.md:474 defines the retention period and docs/SPEC.md:497 uses a strict age comparison. src/main.py:846 calls cleanup from the scheduler. The fixture fixes the clock at March 17, 2026 at noon UTC, making February 15 at noon the 30-day cutoff.

Repair the age comparison for both stored formats and add the fixed-clock test at the existing retention owner. Comparing Julian dates in the scratch trial produced the two correct surviving IDs and both expired vector requests for each format.

History comparison — unmatched in reviewed history. November 26 retained_good_tests praised the age/cap keeper. November 27 R09 cites PR #18, whose real-SQLite work landed through #17 and verified exact retained IDs. Neither recorded a representation-dependent cutoff on one day. November 26 planet_cf-01 through -05 and the November 29 manual-disable recovery finding concern other contracts.

Evidence classification — witnessed, product behavior, missed fault.

[tests/unit/test_retention_policy.py L141](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_retention_policy.py#L141) [src/content_processor.py L145](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/content_processor.py#L145) [docs/SPEC.md L474](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/docs/SPEC.md#L474) [docs/SPEC.md L497](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/docs/SPEC.md#L497) [src/main.py L846](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L846) [src/main.py L1212](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L1212) [src/main.py L2140](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L2140) [src/main.py L2163](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L2163)

### The migrated SQLite test distinguishes a broken per-feed cap from equivalent SQL

Keep the two newest entries in the capped feed, remove the third, preserve qualifying entries in other feeds, and request the exact deleted vector IDs.

tests/mocks/sqlite_d1.py:42 executes statements through sqlite3, and tests/mocks/sqlite_d1.py:74 loads every migration. Disabling the rank predicate left extra ID 3 and failed the persisted-set assertion at tests/unit/test_retention_policy.py:160. Reversing the operands from rn > ? to ? < rn passed all six tests. The separate Vectorize-failure fixture at tests/unit/test_retention_policy.py:214 verifies the error counters through a deliberate throwing dependency.

Expected behavior comes from docs/SPEC.md:478 specifies a per-feed maximum. tests/unit/test_retention_policy.py:128 seeds three distinct feeds. tests/unit/test_retention_policy.py:158 expects named persisted survivors and deleted IDs. Its undated first_seen fallback is explicitly characterized at line 115.

Retain the persisted-row, vector-ID and counter checks beside the cutoff regression. Preserve the controlled provider-error case for its distinct error-accounting contract.

History comparison — known replay. The November 26 retained_good_tests entry for tests/unit/test_retention_policy.py:110 identifies this exact keeper. PR #18, cited by November 27 R09 and integrated through PR #17, established the migration-backed retention check and restored entries_scanned coverage.

Evidence classification — retained, positive control.

[tests/unit/test_retention_policy.py L128](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_retention_policy.py#L128) [tests/unit/test_retention_policy.py L158](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_retention_policy.py#L158) [tests/unit/test_retention_policy.py L160](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_retention_policy.py#L160) [tests/unit/test_retention_policy.py L214](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_retention_policy.py#L214) [tests/mocks/sqlite_d1.py L42](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/mocks/sqlite_d1.py#L42) [tests/mocks/sqlite_d1.py L74](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/mocks/sqlite_d1.py#L74) [docs/SPEC.md L478](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/docs/SPEC.md#L478)

## Executed checks

**Baseline** — Exit 0. All six frozen retention tests passed on the clean scratch copy.

```text
python3 evidence/public/planet_cf/replay.py baseline
```

**Fault** — Exit 1. One failed and five passed. Disabling the rank limit left IDs {1,2,3,5} where the real-engine case expected {1,2,5}.

```text
python3 evidence/public/planet_cf/replay.py cap-fault
```

**Allowed** — Exit 0. Reversing the rank comparison operands preserved the cap. All six passed.

```text
python3 evidence/public/planet_cf/replay.py equivalent
```

**Control** — Exit 1. The RSS-writer timestamp form left the second-before row and requested only one deletion. The paired SQLite datetime() representation passed with the same four instants.

```text
python3 evidence/public/planet_cf/replay.py cutoff
```

**Control** — Exit 0. The six existing tests and both independent cutoff cases passed. Each encoding kept at-cutoff and second-after, and requested both expired IDs.

```text
python3 evidence/public/planet_cf/replay.py repaired-cutoff
```

## Invariant owner and independent checks

EntryContentProcessor emits the publication date (src/content_processor.py:133). _upsert_entry also obtains SQLite CURRENT_TIMESTAMP for missing publication dates and leaves previously persisted dates in place on conflict (src/main.py:1212). The schema stores text (migrations/001_initial.sql:44), and the first_seen migration backfills from existing dates (migrations/003_add_first_seen.sql:15). A single write representation can constrain future rows. The cleanup boundary must still compare existing values chronologically. Keep the independent per-feed rank, durable row identity and provider error checks.

## Proposed pull requests

### Create · Fix the RSS retention cutoff for existing timestamp formats

The scheduled-retention owner can repair the comparison and add before/equal/after inputs to its migrated-SQLite tests. Keep the existing rank, undated and error fixtures. Both stored formats must produce the two expected survivors and exact vector deletion requests.

All eight frozen PR heads and complete file lists were checked. #23 changes only inactive-feed display tests, #19 changes CI migration-test selection, #14 migrates adapter internals, #2 changes RSS description fallback, and #12 covers duplicate-feed submission. #15 describes a broad re-audit and shares src/main.py. Its scope does not identify this repair. #22 updates actions and #8 adds an illustration. None lists tests/unit/test_retention_policy.py.

## Limits

- Local execution used CPython 3.12, feedparser, the repository’s Workers stand-in, migrated SQLite and a recording Vectorize double. The observed vector effect is the IDs requested. Hosted D1 binding behavior and actual vector deletion were unverified.
- The fixture invoked the production upsert and retention methods. The scheduler call was traced in source. Network fetching, the complete cron workflow and other date-based queries were outside the replay.

## Tooling observation

A migration-backed fixture can still miss disagreement between the real writers’ timestamp representations. Holding the row IDs and instants fixed while varying only the stored representation isolated that failure. The independent cap fault also demonstrated which older assertions should survive a repair.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/check.yml](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/.github/workflows/check.yml) | `b9a4d9ebcadb2b67c8a34b0ac5e60a56a0ebc16c` |
| [.github/workflows/e2e.yml](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/.github/workflows/e2e.yml) | `ac0f12b1236c526c2be51a3034df4611e98560c0` |
| [Makefile](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/Makefile) | `557dcfe3868abd3a3ba64d035e12a1515e82639e` |
| [pyproject.toml](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/pyproject.toml) | `54ae9b8a744412c582a08bc699d4f152ec21103f` |
| [docs/SPEC.md](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/docs/SPEC.md) | `cca66c250cf342dbd85bee301eb5af4959a2c122` |
| [docs/TESTING.md](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/docs/TESTING.md) | `b83ae20e554d4f7a824a1e8c11fdc6d4aac41d55` |
| [migrations/001_initial.sql](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/migrations/001_initial.sql) | `58fa32bb259dc415a25b83bfd3337d9814fd9735` |
| [migrations/002_seed_admins.sql](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/migrations/002_seed_admins.sql) | `766e349bfa4a75e96d94962ec630194fde973592` |
| [migrations/003_add_first_seen.sql](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/migrations/003_add_first_seen.sql) | `0faea837fa77d25e4bc769e17c638f376a1c83aa` |
| [migrations/004_add_last_entry_at.sql](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/migrations/004_add_last_entry_at.sql) | `3d7d27339ff874069fb5b25958f8051b28460843` |
| [migrations/005_create_applied_migrations.sql](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/migrations/005_create_applied_migrations.sql) | `aa38114a81686407d2bed0123b424280c909603a` |
| [src/config.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/config.py) | `638be34a7e607d5cb7a7ee829f99e6c7df10f647` |
| [src/content_processor.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/content_processor.py) | `ceb3b34745d6004daac72f352b23ccf48a78cdeb` |
| [src/main.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py) | `4f15d105d6dff00a57f8bb2da46627fa9bbf963a` |
| [src/wrappers.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/wrappers.py) | `cbaea5b8295d7bfd0261135b8e37c748f1697325` |
| [tests/conftest.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/conftest.py) | `a2d8fb3b9b088a685a0640b4868ba589e70b2d12` |
| [tests/fixtures/factories.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/fixtures/factories.py) | `c5affc92892fd41df7eff106a84e07db220a4127` |
| [tests/mocks/__init__.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/mocks/__init__.py) | `893c1c055663b346e435ced75107e5aa994ceff9` |
| [tests/mocks/d1.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/mocks/d1.py) | `a3623cb550cd4f373bf472e9937be1f86ed755b0` |
| [tests/mocks/sqlite_d1.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/mocks/sqlite_d1.py) | `52d2609fee502ed55b34ea54a759532dde09a905` |
| [tests/unit/test_retention_policy.py](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_retention_policy.py) | `64a5be869751dd1333b0b39f03850d7a22e01b68` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [baseline-result.txt](../evidence/planet_cf/baseline-result.txt) | `0cd04bb1b9dffa6483cdadd1812632be3c7f3a7e3df87c2549f663ca7ace94f4` |
| [cap-fault-result.txt](../evidence/planet_cf/cap-fault-result.txt) | `95581e1bd929a299d25388d3e2ba0a7f651217a49d244c17bca0f0541376b5fc` |
| [cutoff-paired.txt](../evidence/planet_cf/cutoff-paired.txt) | `c9a67932ade275aaf70a6fa4a6d4f911f522955f5392c205a4da95f4a45e3dd1` |
| [equivalent-result.txt](../evidence/planet_cf/equivalent-result.txt) | `dba3db889e621693c199804e75cab0a3a1a1da81d08e0aabe0174ce99f1cec90` |
| [preflight/baseline.txt](../evidence/planet_cf/preflight/baseline.txt) | `189a0b227fc0139bfa349935459204cb35c74be289dfb81d9e9c179cd10c2ca6` |
| [preflight/cap-fault.txt](../evidence/planet_cf/preflight/cap-fault.txt) | `28b49344e4fe48ca27523b3a951fd0018a7f971fca1c2b77ff7b8740a0f655cc` |
| [preflight/cutoff.txt](../evidence/planet_cf/preflight/cutoff.txt) | `262de704fb35f510140ab64436e2ea0e3220bbcf29dce473b8eda0e62a846f26` |
| [preflight/equivalent.txt](../evidence/planet_cf/preflight/equivalent.txt) | `e4bcecec70fb352fb219a53436e92d963fe1d0a82e5c1952412d2611fe3346d9` |
| [preflight/repaired-cutoff.txt](../evidence/planet_cf/preflight/repaired-cutoff.txt) | `85b3878ac99f825ea37dc3f99f75f83cf508ec8e938ec9e19bb241da5a1a4739` |
| [repaired-cutoff-paired.txt](../evidence/planet_cf/repaired-cutoff-paired.txt) | `8fde80e415110dd5bebc7cc78453f7ac7b4106ce9a0fcdd8ca21006c7d7a05c2` |
| [replay.py](../evidence/planet_cf/replay.py) | `08cb2ea97318cf83fd6b04ed00755f2fb75e67844fce661800ba94f68a23c053` |
| [retention_cutoff_case.py](../evidence/planet_cf/retention_cutoff_case.py) | `77e5c0d5b35ec427b36a133a0ffbf6ad0db4e2b59a11a96d5547488f23e88292` |
| [single-representation/cutoff-result.txt](../evidence/planet_cf/single-representation/cutoff-result.txt) | `1dc20ce81d74b11375d8425c92de1a3523dcc31a3dbb36abda1a5c8d42181d79` |
| [single-representation/repaired-cutoff-result.txt](../evidence/planet_cf/single-representation/repaired-cutoff-result.txt) | `b3610259424e4052f98e792431796ee27aea5bf01a6b643be981337b93d6490f` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node, codecov/codecov-action, actions/upload-artifact - Update #1731587119](https://github.com/adewale/planet_cf/actions/runs/45742196125) | dynamic | success |
| [github_actions in /. - Update #1731587040](https://github.com/adewale/planet_cf/actions/runs/45742193077) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node, codecov/codecov-action, actions/upload-artifact - Update #1715589414](https://github.com/adewale/planet_cf/actions/runs/44444071675) | dynamic | success |
| [github_actions in /. - Update #1715589341](https://github.com/adewale/planet_cf/actions/runs/44444068012) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node, codecov/codecov-action, actions/upload-artifact - Update #1697278521](https://github.com/adewale/planet_cf/actions/runs/43141195666) | dynamic | success |
| [github_actions in /. - Update #1697278428](https://github.com/adewale/planet_cf/actions/runs/43141192503) | dynamic | success |
| [github_actions in /. - Update #1683222074](https://github.com/adewale/planet_cf/actions/runs/42037776469) | dynamic | success |
| [github_actions in /. - Update #1683222045](https://github.com/adewale/planet_cf/actions/runs/42037773996) | dynamic | success |
| [Action pinning](https://github.com/adewale/planet_cf/actions/runs/42037765753) | push | success |
| [Check](https://github.com/adewale/planet_cf/actions/runs/42037765776) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#17 Make CI gates able to fail, run D1-backed tests on SQLite, fix auto-init on D1](https://github.com/adewale/planet_cf/pull/17) | `tests/mocks/sqlite_d1.py`, `tests/unit/test_retention_policy.py` |
| [#18 Test audit pilot: run D1-backed tests on SQLite from migrations; fix auto-init on D1](https://github.com/adewale/planet_cf/pull/18) | `src/main.py`, `tests/mocks/sqlite_d1.py`, `tests/unit/test_retention_policy.py` |
| [#23 Execute inactive-feed behavior against real SQLite queries](https://github.com/adewale/planet_cf/pull/23) | `src/main.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#22 Bump the github-actions group with 5 updates](https://github.com/adewale/planet_cf/pull/22) | 2 |
| [#23 Execute inactive-feed behavior against real SQLite queries](https://github.com/adewale/planet_cf/pull/23) | 1 |
| [#19 Run migration schema tests once in CI](https://github.com/adewale/planet_cf/pull/19) | 1 |
| [#15 Add consolidated re-audit report (2026-06-13)](https://github.com/adewale/planet_cf/pull/15) | 98 |
| [#14 Migrate wrapper internals to CFBoundary](https://github.com/adewale/planet_cf/pull/14) | 33 |
| [#12 Add duplicate feed URL detection to _add_feed](https://github.com/adewale/planet_cf/pull/12) | 2 |
| [#8 Add Planet CF illustration using visual metaphor framework](https://github.com/adewale/planet_cf/pull/8) | 2 |
| [#2 Add description fallback for RSS feed content extraction](https://github.com/adewale/planet_cf/pull/2) | 3 |
