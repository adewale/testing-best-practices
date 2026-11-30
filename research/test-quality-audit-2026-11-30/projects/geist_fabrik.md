# adewale/geist_fabrik

GeistFabrik creates the documented SQLite link index and reserves the writer lock before reading the schema version. Two persistence tests give misleading signals. A v5 upgrade with the index columns reversed passed all 19 cases in the sampled module. Equivalent SQL that still reserved the lock failed the lock-order case. Both findings concern the tests.

Frozen default branch `main` at [`d4d90c693f83`](https://github.com/adewale/geist_fabrik/tree/d4d90c693f83265e14cbe37060a578c31e642cae).

## Reviewed scope

The complete tree has 839 blobs. Under the pytest naming convention there are 130 test modules, including 117 unit, 12 integration and one artifact module. The sample covers the fresh and v5 link-index definitions and writer ownership at the migration version read. Real-vault orphan membership and historical data preservation supply independent checks. Model quality, packaging, journal recovery and application-wide performance were outside the sample.

**Fast unit and integration lanes** — .github/workflows/test.yml:63 runs uv run pytest tests/unit with the four-marker exclusion, timeout, firing and coverage gates. The integration lane uses the same selection at .github/workflows/test.yml:69. Main pushes and PRs targeting main trigger the matrix.

Exact-SHA Test run 42037412062 succeeded on Ubuntu 3.11/3.12 and macOS 3.11. Ubuntu 3.12 job 127279042223 recorded 2,181 unit passes, one skip and eight deselections, followed by 81 integration passes and nine deselections. The retained ci-selected.txt excerpt shows the reviewed nodes by name. Locally, 19 unchanged persistence cases ran under reduced pytest setup.

**Scheduled model and performance tiers** — .github/workflows/scheduled-tiers.yml:65 selects production_model. The separate job at .github/workflows/scheduled-tiers.yml:108 selects slow or benchmark with production_model excluded, weekly or by dispatch.

Exact-SHA scheduled run 45212339094 succeeded on November 23 in both jobs. The newest cached branch run on November 26 was Dependabot. Local trials exercised SQLite only.

## Findings and retained proof

### The v5 upgrade test accepts the published index with its columns reversed

A fresh database and a supported legacy upgrade install idx_links_target_source with target as the first key and source_path as the second.

test_migration_v5_to_v6_adds_composite_index checks the name at tests/unit/test_sqlite_persistence.py:399. test_composite_index_improves_orphan_query discards EXPLAIN output at tests/unit/test_sqlite_persistence.py:520 and asserts that the outgoing-only source is an orphan at tests/unit/test_sqlite_persistence.py:528. VaultContext.orphans checks both directions at src/geistfabrik/vault_context.py:993. Reversing only the historical DDL left all 19 persistence cases green. PRAGMA index_info on the reopened migration returned [source_path, target] and fresh initialization returned [target, source_path]. Explicit ASC on both columns passed the metadata check.

Expected behavior comes from CHANGELOG.md:996 publishes the ordered v6 index and CHANGELOG.md:999 documents automatic upgrade from v5. The fresh and historical writers are src/geistfabrik/schema.py:56 and src/geistfabrik/schema.py:494. Vault construction opens the database through init_db at src/geistfabrik/vault.py:78.

Assert the ordered columns through SQLite after the existing v5 fixture migrates and on a fresh database. Retire the hand-written orphan query's performance claim. Keep the real-vault orphan membership check at tests/unit/test_vault_context.py:225, including its outgoing-only example at tests/unit/test_vault_context.py:195.

History comparison — unmatched in reviewed history. The November 26 inventory sampled this persistence file, but findings geist_fabrik-01 through geist_fabrik-03 addressed journal recovery, release delivery and wheel search. The November 29 journal recovery sections concern files and commit identity.

Evidence classification — witnessed, missed fault.

[tests/unit/test_sqlite_persistence.py L399](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L399) [tests/unit/test_sqlite_persistence.py L520](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L520) [tests/unit/test_sqlite_persistence.py L528](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L528) [src/geistfabrik/vault_context.py L993](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/vault_context.py#L993) [src/geistfabrik/schema.py L56](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/schema.py#L56) [src/geistfabrik/schema.py L494](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/schema.py#L494) [src/geistfabrik/vault.py L78](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/vault.py#L78) [CHANGELOG.md L996](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/CHANGELOG.md#L996) [CHANGELOG.md L999](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/CHANGELOG.md#L999)

### The lock-order test rejects an equivalent SQLite transaction

A second writer must be unable to reserve the database when a migration reads its version.

test_migration_validates_version_after_acquiring_writer_lock looks up two complete trace strings at tests/unit/test_sqlite_persistence.py:340. With BEGIN IMMEDIATE TRANSACTION, it failed with ValueError although an independent connection received SQLITE_BUSY at the version read, as on the clean revision. BEGIN DEFERRED failed the same test and let the independent writer acquire the reservation. In both cases, the other 18 persistence cases passed.

Expected behavior comes from src/geistfabrik/schema.py:322 defines writer ownership. src/geistfabrik/schema.py:327 explains the risk of changing the version between inspection and update. migrate_schema delegates to this owner at src/geistfabrik/schema.py:382.

Use a temporary file and a second connection with zero busy timeout. Observe SQLite's version read and check the competing writer's result. Preserve the negative control using a deferred transaction and accept both equivalent immediate transaction forms.

History comparison — unmatched in reviewed history. November 26 geist_fabrik-01 and the November 29 section “One writer can remove another writer’s recovery files” concern journal publication and cleanup. Neither finding concerns migration trace matching.

Evidence classification — witnessed, rejected allowed change.

[tests/unit/test_sqlite_persistence.py L340](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L340) [src/geistfabrik/schema.py L322](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/schema.py#L322) [src/geistfabrik/schema.py L327](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/schema.py#L327) [src/geistfabrik/schema.py L382](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/schema.py#L382)

### Historical migration fixtures verify stored user data after reopen

Supported databases preserve existing notes, links, tags, embeddings and session data during automatic upgrade.

test_frozen_historical_database_migrates_without_losing_data reopens each v3/v4 database through a new SQLite connection at tests/unit/test_sqlite_persistence.py:232, checks the persisted values at tests/unit/test_sqlite_persistence.py:235 and checks foreign keys at tests/unit/test_sqlite_persistence.py:265. Both parameter rows passed in the pinned CI log and the reduced local run. tests/unit/test_correctness_security.py:87 separately enters via Vault for v6/v7 and reads the sentinel at tests/unit/test_correctness_security.py:95.

Expected behavior comes from CLAUDE.md:725 requires automatic migrations for additive changes and CLAUDE.md:732 calls for preservation of existing data. The historical fixture inserts independent sentinel values at tests/unit/test_sqlite_persistence.py:201.

Retain the historical fixtures, their known values and the Vault entry-point check through changes to the index and lock assertions.

History comparison — no finding. The November 26 retained journal-process test independently reads committed journal data. These keepers exercise upgrade compatibility with historical database layouts.

Evidence classification — retained, positive control.

[tests/unit/test_correctness_security.py L87](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_correctness_security.py#L87) [tests/unit/test_correctness_security.py L95](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_correctness_security.py#L95) [tests/unit/test_sqlite_persistence.py L201](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L201) [tests/unit/test_sqlite_persistence.py L232](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L232) [tests/unit/test_sqlite_persistence.py L235](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L235) [tests/unit/test_sqlite_persistence.py L265](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py#L265) [CLAUDE.md L725](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/CLAUDE.md#L725) [CLAUDE.md L732](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/CLAUDE.md#L732)

## Executed checks

**Baseline** — Exit 0. The unchanged persistence test module passed all 19 cases in the reduced pytest environment on Python 3.12.14 and SQLite 3.53.1.

```text
From evidence/public/geist_fabrik, run /tmp/test-audit-validation/bin/python replay.py baseline native
```

**Control** — Exit 0 in each process. The reopened v5 upgrade and fresh database both reported [target, source_path]. The competing writer received SQLITE_BUSY at the version read.

```text
From evidence/public/geist_fabrik, run /tmp/test-audit-validation/bin/python replay.py baseline index and /tmp/test-audit-validation/bin/python replay.py baseline lock
```

**Fault** — The reduced persistence module exited 0 with 19 passes. The independent index check exited 1. Only the reopened v5 upgrade had [source_path, target].

```text
From evidence/public/geist_fabrik, run /tmp/test-audit-validation/bin/python replay.py index-fault native and /tmp/test-audit-validation/bin/python replay.py index-fault index
```

**Allowed** — Both exited 0 after the migration spelled out ASC on the two published keys. The reduced module passed 19 cases and both databases had the expected order.

```text
From evidence/public/geist_fabrik, run /tmp/test-audit-validation/bin/python replay.py index-allowed native and /tmp/test-audit-validation/bin/python replay.py index-allowed index
```

**Fault** — Both exited 1 with a deferred transaction. The native trace check failed at line 340, with 18 other cases passing. The competing writer acquired the lock at the version read.

```text
From evidence/public/geist_fabrik, run /tmp/test-audit-validation/bin/python replay.py lock-fault native and /tmp/test-audit-validation/bin/python replay.py lock-fault lock
```

**Allowed** — BEGIN IMMEDIATE TRANSACTION gave 18 passes and one failure at line 340, exit 1. The peer observed SQLITE_BUSY, exit 0 for the independent check.

```text
From evidence/public/geist_fabrik, run /tmp/test-audit-validation/bin/python replay.py allowed native and /tmp/test-audit-validation/bin/python replay.py allowed lock
```

## Invariant owner and independent checks

init_db and migrate_schema already route version validation and updates through _upgrade_and_reconcile at src/geistfabrik/schema.py:300 and src/geistfabrik/schema.py:382. Keeping the lock acquisition there gives both callers the same ordering. The two index declarations at src/geistfabrik/schema.py:56 and src/geistfabrik/schema.py:494 could share one ordered definition. Independently inspect the fresh and migrated databases because CREATE INDEX IF NOT EXISTS preserves a pre-existing same-name index. Historical row checks and cross-connection lock checks still exercise SQLite's behavior.

## Proposed pull requests

### Create · Verify the v5 link-index order and migration writer lock in SQLite

One schema-test change can cover both findings. Use the existing v5 fixture and PRAGMA index_info, retain the real-vault orphan fixture, and replace the trace literal with a competing writer at the version read. Acceptance is a clear failure for reversed historical columns and deferred locking, with explicit ASC and BEGIN IMMEDIATE TRANSACTION passing.

Verified draft #96 adds local topic memberships and touches schema.py and vault_context.py among its 78 files. Its description and complete file list show no change to test_sqlite_persistence.py, test_vault_context.py or test_performance_regression.py. Verified #101 changes only setup-uv in two workflows. A dedicated tests-only change has a separate purpose.

## Limits

- The reduced local pytest run copied the pinned schema module and all 19 cases from its persistence test file. It bypassed the eager package exports and conftests because the local environment lacks sentence-transformers and NumPy. The canonical CI run establishes enrollment under the normal plugins.
- The faults were applied to isolated source copies. Other test modules were not rerun locally with these variants. The SQLite controls measure stored column order and write reservation at the version read. They do not measure latency on a production vault.

## Tooling observation

A SQLite example in the checker-calibration guidance could pair schema introspection after reopen with a zero-timeout competing connection. In this audit those public engine observations distinguished a false pass on the ordered index from a false failure on valid lock syntax.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/test.yml](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/.github/workflows/test.yml) | `7b7256a879e38807eb197ca94cf7127229b70dcf` |
| [.github/workflows/scheduled-tiers.yml](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/.github/workflows/scheduled-tiers.yml) | `264139d58ee18e1ae0470b188af33f56773de8ac` |
| [CLAUDE.md](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/CLAUDE.md) | `51aa2ce52c302b70298ba4f11b638d7dbcc13651` |
| [CHANGELOG.md](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/CHANGELOG.md) | `1cc196e9992dc35c682b176ee11b45f44a40e44a` |
| [pyproject.toml](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/pyproject.toml) | `ae29b9cce5d25045e332c17574e4c75204e22e23` |
| [scripts/validate.sh](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/scripts/validate.sh) | `1436077bc47250deb2575853fe676d7fc7a9a733` |
| [tests/README.md](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/README.md) | `7571d47bb5dc6d1ba3f1ed2da9e4402c46030486` |
| [tests/conftest.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/conftest.py) | `c371c0b422ad3b7e96b99b2a8e4acdb6f292a31e` |
| [tests/unit/conftest.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/conftest.py) | `eefddcfb38c4ef3ad2856e13a76456632d195669` |
| [src/geistfabrik/__init__.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/__init__.py) | `51e188ceb1fcfcc36ec457b35e3e4d6d1a3ca818` |
| [src/geistfabrik/schema.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/schema.py) | `176b4924c7e9ee929f8f703f1c2513fce9d85ccb` |
| [src/geistfabrik/vault.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/vault.py) | `e84387df2814d6dbd879a5155dc522d92bed0306` |
| [src/geistfabrik/vault_context.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/src/geistfabrik/vault_context.py) | `7e288c9217139cdd892f26e974df2a64a4149b07` |
| [tests/unit/test_sqlite_persistence.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_sqlite_persistence.py) | `902d5ef3c11a8ffa365867b9dc73208855a66543` |
| [tests/unit/test_vault_context.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_vault_context.py) | `0f9f78bb2561762312ab26eedf11102200a86cc9` |
| [tests/unit/test_performance_regression.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_performance_regression.py) | `e3a2474e17badc997257848acb0764350c6f6a2c` |
| [tests/unit/test_correctness_security.py](https://github.com/adewale/geist_fabrik/blob/d4d90c693f83265e14cbe37060a578c31e642cae/tests/unit/test_correctness_security.py) | `3a8388d20c59519387098cb8a4f4f02eb7e10232` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [ci-selected.txt](../evidence/geist_fabrik/ci-selected.txt) | `55160866f409cc2390372d77a38e61e35af3bab0975f6ab51aa31517ad87eef0` |
| [observed.json](../evidence/geist_fabrik/observed.json) | `5a9c86db635f7966142cca93db7b4c90b54bc557db696ac6b273ccecf05aa525` |
| [replay.py](../evidence/geist_fabrik/replay.py) | `2537ff5e0d68b9378b155737c4e91d1036431452dc594c6e16576953d7885bcc` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for astral-sh/setup-uv - Update #1731587125](https://github.com/adewale/geist_fabrik/actions/runs/45742196111) | dynamic | success |
| [github_actions in /. - Update #1731587050](https://github.com/adewale/geist_fabrik/actions/runs/45742193253) | dynamic | success |
| [Scheduled tiers](https://github.com/adewale/geist_fabrik/actions/runs/45212339094) | schedule | success |
| [github_actions in / for astral-sh/setup-uv - Update #1715589412](https://github.com/adewale/geist_fabrik/actions/runs/44444070718) | dynamic | success |
| [github_actions in /. - Update #1715589336](https://github.com/adewale/geist_fabrik/actions/runs/44444068673) | dynamic | success |
| [Scheduled tiers](https://github.com/adewale/geist_fabrik/actions/runs/43878536956) | schedule | success |
| [github_actions in / for astral-sh/setup-uv - Update #1697278522](https://github.com/adewale/geist_fabrik/actions/runs/43141195006) | dynamic | success |
| [github_actions in /. - Update #1697278432](https://github.com/adewale/geist_fabrik/actions/runs/43141191533) | dynamic | success |
| [Scheduled tiers](https://github.com/adewale/geist_fabrik/actions/runs/42630108176) | schedule | success |
| [github_actions in /. - Update #1683219778](https://github.com/adewale/geist_fabrik/actions/runs/42037421823) | dynamic | success |
| [github_actions in /. - Update #1683219807](https://github.com/adewale/geist_fabrik/actions/runs/42037423315) | dynamic | success |
| [Action pinning](https://github.com/adewale/geist_fabrik/actions/runs/42037412114) | push | success |
| [Test](https://github.com/adewale/geist_fabrik/actions/runs/42037412062) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#19 fix: Resolve wiki-link targets to notes and fix double-bracketing in …](https://github.com/adewale/geist_fabrik/pull/19) | `tests/unit/test_vault_context.py` |
| [#39 Claude/implement tracery vault spec 011 cu sk6 jtin pp6j83fmk ja k](https://github.com/adewale/geist_fabrik/pull/39) | `tests/unit/test_vault_context.py` |
| [#53 feat: Performance optimizations, helper functions, and comprehensive testing](https://github.com/adewale/geist_fabrik/pull/53) | `tests/unit/test_sqlite_persistence.py` |
| [#86 Stabilize periodic SIGALRM cancellation test](https://github.com/adewale/geist_fabrik/pull/86) | `tests/unit/test_correctness_security.py` |
| [#97 Detect rising and declining vocabulary; reuse similarity state](https://github.com/adewale/geist_fabrik/pull/97) | `tests/unit/test_correctness_security.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#101 Bump astral-sh/setup-uv from 10.1.0 to 10.3.3 in the github-actions group](https://github.com/adewale/geist_fabrik/pull/101) | 2 |
| [#96 feat: automatic local topics and derived note tags](https://github.com/adewale/geist_fabrik/pull/96) | 78 |
