# adewale/tasche

The default-branch preference tests accept a lost voice update and reject equivalent SQL capitalization. The pinned route itself persisted both voices correctly. One small change to the preference tests would put the existing settings read-back contract in CI. The reading-statistics test already detects inclusion of unread words.

Frozen default branch `main` at [`27039ff271fc`](https://github.com/adewale/tasche/tree/27039ff271fc60343a220ca52141fc3e4afafb30).

## Reviewed scope

The frozen tree has 232 files. The test-module inventory includes 31 Python unit modules, two Python E2E modules, 13 frontend unit modules and eight Playwright specs. The local sample ran the entire preference and stats modules and traced their two FastAPI routes to the settings and statistics views. The settings browser test and staging entry point were inspected. The rest of the backend, frontend suites and Cloudflare services were outside the local run.

**Default-branch backend tests** — .github/workflows/ci.yml:29 runs make check on main pushes and PRs. Makefile:58 includes the test target, which runs uv run pytest tests/unit -x -q at Makefile:2.

Exact-SHA CI / check passed on November 5, run 42037988782, job 127281031517. This is also the latest application CI run in the captured branch results. Its saved log shows 1,271 Python tests passed. Local CPython 3.12.14 ran all eight preference tests with binding doubles and all 20 stats tests with migrated SQLite, 28 passed.

**Settings on a deployed Worker** — Makefile:66 defines verify-staging. Makefile:79 runs Playwright against the staging URL. frontend/tests/e2e/immersive-and-settings.spec.js:231 clicks both voice choices and reads each through the backend API.

The two checked-in workflows are CI and Action pinning. No exact-SHA staging receipt was observed. The replay used FastAPI TestClient, a session KV double and local SQLite. The deployed Worker and Playwright were not run.

## Findings and retained proof

### The preference tests accept a lost update and reject equivalent SQL

Saving Orion and then Athena for the same user must make subsequent GETs return Orion and then Athena. Both the first insert and the later conflict update matter.

src/entry.py:212 mounts the route. src/preferences/routes.py:75 writes the voice on conflict, and :81 echoes the request value. tests/unit/test_preferences.py:46 supplies a canned GET. Its PATCH at :80 checks the echo and looks for uppercase ON CONFLICT at :93. With only updated_at written on conflict, the entire module passed 8/8. On the same altered route, PATCH Athena returned 200 and Athena, but the next GET returned Orion. Lowercasing only the conflict-clause keywords failed :93 while both SQLite read-backs remained correct. The unmodified route passed all three reads.

Expected behavior comes from specs/tasche-spec.md:1456 promises persisted, per-user voice choices. frontend/src/views/Settings.jsx:41 saves the selected choice and frontend/src/views/Settings.jsx:70 loads it. The deployed browser scenario checks the independent GET values at frontend/tests/e2e/immersive-and-settings.spec.js:252 and :263.

Use the existing migrated SQLite fixture for the successful PATCH test. Seed the authenticated user's parent row, exercise a first write and a different second write, and assert the following GET each time. Retain missing-row defaults, invalid-input and authentication responses, and the browser scenario.

History comparison — related mechanism. November 27 case R09 cites merged Tasche PR #15, which restored migration-backed search and D1 controls after SQL-text tests lost behavior. The preference conflict update is a distinct owner. November 26 tasche-01 concerns the missing staging schedule, and tasche-02 through tasche-04 concern retry, R2 and TTS checks. November 29's offline coalescing and Save audio findings concern service-worker commands.

Evidence classification — witnessed, missed fault, rejected allowed change.

[frontend/tests/e2e/immersive-and-settings.spec.js L252](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/tests/e2e/immersive-and-settings.spec.js#L252) [frontend/src/views/Settings.jsx L41](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/src/views/Settings.jsx#L41) [frontend/src/views/Settings.jsx L70](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/src/views/Settings.jsx#L70) [tests/unit/test_preferences.py L46](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/unit/test_preferences.py#L46) [src/preferences/routes.py L75](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/preferences/routes.py#L75) [specs/tasche-spec.md L1456](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/specs/tasche-spec.md#L1456) [src/entry.py L212](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/entry.py#L212)

### The stats assertion detects unread words counted as read

The Words read card sums word counts for archived articles. Unread and legacy reading articles contribute zero.

src/entry.py:217 mounts the stats route. tests/unit/test_stats.py:69 calls the route through an authenticated client, and tests/sqlite_d1.py:31 loads the production migrations. Dropping just the archived predicate at src/stats/routes.py:64 left the user predicate intact. The existing assertion at tests/unit/test_stats.py:150 then failed with 11200 == 1500, exit 1. The unmodified module passed.

Expected behavior comes from frontend/src/views/Stats.jsx:76 displays total_words_read. src/stats/routes.py:61 specifies archived articles only. tests/unit/test_stats.py:143 seeds archived rows of 1,200, 300 and NULL, an unread row of 9,000 and a legacy reading row of 700. The expected 1,500 follows directly from those rows.

Keep the migrated SQLite test and its distinct included and excluded article rows. No change is warranted for this assertion.

History comparison — known replay. Merged PR #16, recorded in the November 23 PR audit, introduced hand-counted statistics over real SQLite. This trial independently checks its archived-word assertion. November 27 R09 / PR #15 is the related search-and-D1 repair, and November 26's retained D1 recording covers binding write metadata.

Evidence classification — retained, positive control.

[frontend/src/views/Stats.jsx L76](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/src/views/Stats.jsx#L76) [tests/unit/test_stats.py L143](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/unit/test_stats.py#L143) [tests/unit/test_stats.py L69](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/unit/test_stats.py#L69) [tests/unit/test_stats.py L150](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/unit/test_stats.py#L150) [src/stats/routes.py L61](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/stats/routes.py#L61) [src/stats/routes.py L64](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/stats/routes.py#L64) [tests/sqlite_d1.py L31](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/sqlite_d1.py#L31) [src/entry.py L217](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/entry.py#L217)

## Executed checks

**Baseline** — Pinned preferences and stats modules passed 28 tests, pytest exit 0. The separate audit read-back passed once, pytest exit 0, observing Athena initially, Orion after the first PATCH and Athena after the second. Replay exit 0.

```text
python3 evidence/public/tasche/replay.py baseline
```

**Fault** — On a copied route, the conflict branch updated only the timestamp. Preference module 8 passed, exit 0. The separate read-back failed after the second PATCH, expected Athena and got Orion, exit 1. Replay exit 0 confirms both expected process results.

```text
python3 evidence/public/tasche/replay.py preference-fault
```

**Allowed** — Changing only conflict-clause keyword case gave 1 failure and 7 passes in the preference module, exit 1. Both PATCH/GET read-backs passed, exit 0. Replay exit 0.

```text
python3 evidence/public/tasche/replay.py preference-allowed
```

**Fault** — Including all reading statuses in the word sum caused the existing TestTotals::test_words_read_sums_archived_articles_only to fail with 11,200 against 1,500, exit 1. Replay exit 0.

```text
python3 evidence/public/tasche/replay.py stats-fault
```

## Invariant owner and independent checks

The preference PATCH handler validates the requested choice at src/preferences/routes.py:61 and owns the atomic insert/update at :73. migrations/0006_user_preferences.sql:2 gives each user one row and :3 constrains non-null stored voices. Either voice is valid, so preserving the latest choice needs an independent read of that row. Keep the API validation and authentication checks. The stats query derives a total across valid article states, for which seeded rows provide an independent arithmetic check.

## Proposed pull requests

### Create · Verify voice preference updates through migrated SQLite

Replace the successful PATCH test's SQL-spelling assertions at tests/unit/test_preferences.py:85 with the settings round-trip. The omitted conflict update must fail the second GET, and SQL keyword case must stay interchangeable. Keep the deployed settings check and focused error cases.

Frozen open PR heads and complete changed-file lists were verified. #12 migrates Worker wrappers and shared test fixtures, #13 hardens article, TTS and other boundaries, and #18 updates CI action pins. None changes src/preferences/routes.py or tests/unit/test_preferences.py. The proposed test reuses tests/sqlite_d1.py without changing the shared wrapper.

## Limits

- The local preference read-back is an audit witness outside the target suite. The local server ran as CPython FastAPI with a session double and real SQLite over eight migrations. It supplies no deployed D1, Pyodide, browser or staging receipt.
- Only the two named backend modules were rerun locally. The frozen hosted log supplies the broader CI counts. The current snapshot persisted the observed preference updates correctly.

## Tooling observation

The migrated SQLite fixture and the deployed browser spec independently identified the meaning of a successful PATCH. Looking for the same read-back in both tiers narrowed the finding to the routine backend gate and avoided proposing another browser test.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/.github/workflows/ci.yml) | `8aee0803b369d848571714fcd5342bcd5125614a` |
| [CLAUDE.md](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/CLAUDE.md) | `645454b40b848e398dd4615bf008601c30465f53` |
| [Makefile](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/Makefile) | `88577fcde6519fd3ccc15615a5c029ab250c19fa` |
| [conftest.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/conftest.py) | `ab9ec213ca046124e682af318a2ac1d340d0a3e1` |
| [pyproject.toml](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/pyproject.toml) | `ef15eaf943f23bdd7f09e0f63b72fdaa22270e34` |
| [specs/tasche-spec.md](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/specs/tasche-spec.md) | `118caad32faec660cd0b491a834f9af3e69f6fae` |
| [frontend/src/api.js](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/src/api.js) | `48305e8963ac63e14106f20ec9da0bcbd7e94e5c` |
| [frontend/src/views/Settings.jsx](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/src/views/Settings.jsx) | `ea81d072e53165e923de891b68b4b09871bf0736` |
| [frontend/src/views/Stats.jsx](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/src/views/Stats.jsx) | `a9cafab219f518a33441c1275fd007445134b42b` |
| [frontend/tests/e2e/immersive-and-settings.spec.js](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/frontend/tests/e2e/immersive-and-settings.spec.js) | `76cf35b6ac4ea795d79aece89aca48892e13d3d9` |
| [migrations/0001_initial.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0001_initial.sql) | `7ff86bc741be1f7958d037d59bc77956620f0010` |
| [migrations/0002_unique_url.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0002_unique_url.sql) | `cd9b02a8563aae405d6e58c852a733925e1e4a28` |
| [migrations/0003_original_status.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0003_original_status.sql) | `97fd09817727537a567051e913c90108340e09a1` |
| [migrations/0004_tag_rules.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0004_tag_rules.sql) | `e6f20bd4e4bb83064feeee6a802594c429bf40ed` |
| [migrations/0005_remove_reading_status.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0005_remove_reading_status.sql) | `09d2fa4957957d7e6fdadf81ceae04be0594b693` |
| [migrations/0006_user_preferences.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0006_user_preferences.sql) | `582e10e253bcc21c42e3bd39e8de50e17ac9188d` |
| [migrations/0007_drop_tag_rules.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0007_drop_tag_rules.sql) | `c752eb7ca84a7307f4f3b10ceb4f2825d4f9331d` |
| [migrations/0008_audio_generated_at.sql](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/migrations/0008_audio_generated_at.sql) | `f324bcf7d8a09703e704937d46f41b50304789c9` |
| [src/__init__.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/__init__.py) | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| [src/auth/__init__.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/auth/__init__.py) | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| [src/auth/dependencies.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/auth/dependencies.py) | `1b0ce5238f3ee83e5c65bdc0970f9c9e9826b3f5` |
| [src/auth/session.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/auth/session.py) | `8260fcd8768ab7cd86c6d60ee9cb9fbe91211f9e` |
| [src/entry.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/entry.py) | `287bd44112109614b07dbf5307e3f44f3050fcd9` |
| [src/preferences/__init__.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/preferences/__init__.py) | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| [src/preferences/routes.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/preferences/routes.py) | `ea47f51d368b92811d3e65869d07ee52d97d7225` |
| [src/stats/__init__.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/stats/__init__.py) | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| [src/stats/routes.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/stats/routes.py) | `96adb898195a31f5519b836e1fbc679371a21731` |
| [src/utils.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/utils.py) | `332aabddb4ba38bed4a8bf4ec34d60ba5266459e` |
| [src/wide_event.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/wide_event.py) | `4cec7a185e871ec1f0dbcd790368db76e69fa1dd` |
| [src/wrappers.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/src/wrappers.py) | `419d9d5c199b922aaead7ad614d272f5a72a8646` |
| [tests/__init__.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/__init__.py) | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| [tests/conftest.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/conftest.py) | `4707ebfea36566f62f23e775043bdc1702cc418c` |
| [tests/e2e/conftest.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/e2e/conftest.py) | `3224b3485071fff851f7dd6664d6a70ad38c2e29` |
| [tests/sqlite_d1.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/sqlite_d1.py) | `4776df8b40059690a3983cc14ad589199692f9c6` |
| [tests/unit/__init__.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/unit/__init__.py) | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| [tests/unit/test_preferences.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/unit/test_preferences.py) | `7cf64695c8ef2f20d01c3e11e4e90039bab1d9c0` |
| [tests/unit/test_stats.py](https://github.com/adewale/tasche/blob/27039ff271fc60343a220ca52141fc3e4afafb30/tests/unit/test_stats.py) | `4b15011e6fa4a853f46714f66d894779fb47376b` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [baseline.log](../evidence/tasche/baseline.log) | `8816fa773f1d55bc68dd89e899df504f468146068917b2204f9151c1656e3c0a` |
| [preference-allowed.log](../evidence/tasche/preference-allowed.log) | `27fb99b844bea5ac5f37d1571fd43a8b0d32560d7f856f6a7a083a945d8d37f7` |
| [preference-fault.log](../evidence/tasche/preference-fault.log) | `b23202aa01e8ee39865bfae3ef39435d79369e31f368a75c8eb2da0c2545604b` |
| [replay.py](../evidence/tasche/replay.py) | `81aec6ed8caf3fba34cd69596ff593fb520b3cd1558c99292324054a0a1f9707` |
| [stats-fault.log](../evidence/tasche/stats-fault.log) | `fa5ba603e1e2016ad07180e45cf8a32a6f7a59201b0098d136dd62acb6f54aab` |
| [test_voice_readback.py](../evidence/tasche/test_voice_readback.py) | `bc26f594eb3e868fc112098632f18a02f224fcead4d075b7fb8b747431762261` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1733023590](https://github.com/adewale/tasche/actions/runs/45861531357) | dynamic | success |
| [github_actions in /. - Update #1733023502](https://github.com/adewale/tasche/actions/runs/45861529083) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1716867382](https://github.com/adewale/tasche/actions/runs/44569512940) | dynamic | success |
| [github_actions in /. - Update #1716867302](https://github.com/adewale/tasche/actions/runs/44569508931) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1698755699](https://github.com/adewale/tasche/actions/runs/43261990385) | dynamic | success |
| [github_actions in /. - Update #1698755618](https://github.com/adewale/tasche/actions/runs/43261987964) | dynamic | success |
| [github_actions in /. - Update #1683543338](https://github.com/adewale/tasche/actions/runs/42067619393) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1683543383](https://github.com/adewale/tasche/actions/runs/42067610243) | dynamic | success |
| [github_actions in /. - Update #1683223794](https://github.com/adewale/tasche/actions/runs/42038007655) | dynamic | success |
| [github_actions in /. - Update #1683223716](https://github.com/adewale/tasche/actions/runs/42038000196) | dynamic | success |
| [CI](https://github.com/adewale/tasche/actions/runs/42037988782) | push | success |
| [Action pinning](https://github.com/adewale/tasche/actions/runs/42037988794) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#16 Test audit: run stats SQL on real SQLite, fix two stats bugs, replace chunk-count pin](https://github.com/adewale/tasche/pull/16) | `src/stats/routes.py`, `tests/sqlite_d1.py`, `tests/unit/test_stats.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#18 Bump the github-actions group with 3 updates](https://github.com/adewale/tasche/pull/18) | 1 |
| [#13 Address 2026-06-12 security audit findings](https://github.com/adewale/tasche/pull/13) | 45 |
| [#12 Migrate wrapper internals to CFBoundary](https://github.com/adewale/tasche/pull/12) | 38 |
