# Hourly recovery re-enables a feed an administrator disabled

**Witnessed** at `adewale/planet_cf` revision `13ca54a7b5702927cdadd9f4791bb9b4cea8544c`. The dashboard's enable/disable switch accepted a disable request for a healthy feed. With the default recovery settings, the first hourly run turned it back on and queued a recovery fetch. The next run queued it as an ordinary active feed. No administrator enabled it between runs. The switch is documented as an admin feed-management setting. [docs/SPEC.md:2139–2159](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/docs/SPEC.md#L2139-L2159) · [src/templates.py:419–433](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/templates.py#L419-L433) · [src/config.py:42–53](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/config.py#L42-L53)

| Transition | Owner and durable effect |
| --- | --- |
| Active → manually disabled | The dashboard posts the unchecked value. The admin route writes `is_active = 0` and returns success. The feed still has zero failures. [assets/static/admin.js:167–178](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/assets/static/admin.js#L167-L178) · [src/main.py:2911–2919](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L2911-L2919) · [src/main.py:3287–3313](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L3287-L3313) |
| Active → suspended after repeated failures | The failure handler increments the counter and writes the same zero at the configured threshold. The schema stores a single activation flag. [src/main.py:1445–1467](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L1445-L1467) · [migrations/001_initial.sql:17–28](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/migrations/001_initial.sql#L17-L28) |
| Either disabled state → active and queued | The recovery scheduler selects up to two inactive feeds by default, ordered by most recent update. For each it sets the flag to one, clears the failure state, then sends a recovery job. Future cron runs select that feed as active. [src/main.py:756–796](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L756-L796) · [src/main.py:716–751](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L716-L751) |

The local replay called the production HTTP entry point with the dashboard's toggle request and read the result through `GET /admin/feeds`. It drove a second feed through ten calls to the production failure recorder and left a third active. Both inactive feeds fit within the default limit. [src/main.py:675–697](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L675-L697) · [src/main.py:3018–3023](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/src/main.py#L3018-L3023) · [Replay script](../../evidence/public/planet_cf/manual_disable.py)

| Feed | Before cron, active / failures | After first cron, active / failures | First queue message | Second queue message |
| --- | --- | --- | --- | --- |
| Manually disabled, HTTP 200 | 0 / 0 | 1 / 0 | Recovery | Ordinary |
| Disabled after ten failures | 0 / 10 | 1 / 0 | Recovery | Ordinary |
| Active throughout | 1 / 0 | 1 / 0 | Ordinary | Ordinary |

Give the admin command sole ownership of an enabled preference and store failure suspension separately. Ordinary scheduling should require an enabled feed with no failure suspension. Recovery should clear only a failure suspension on a still-enabled feed and enqueue only after that guarded write succeeds. This preserves the working recovery path while keeping the admin's choice in force.

**Checks.** From the pinned source root, the following commands used the locally available Python dependencies. The replay exited 1 on its assertion that a manually disabled feed stays paused. The two existing tests passed. Each checks one of the two operations in isolation. [tests/unit/test_admin_operations.py:131–141](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_admin_operations.py#L131-L141) · [tests/unit/test_feed_recovery.py:63–118](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/unit/test_feed_recovery.py#L63-L118)

```sh
export PYTHONPATH=/tmp/planet-cf-assess-6401cafd/deps
python -B ../../evidence/public/planet_cf/manual_disable.py
PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -o addopts= -p no:cacheprovider \
  tests/unit/test_admin_operations.py::TestUpdateFeed::test_update_feed_is_active \
  tests/unit/test_feed_recovery.py::TestSchedulerRecovery::test_recovery_reenables_and_enqueues_up_to_the_limit
```

The replay used the repository's Workers request/response doubles, a test admin session, SQLite loaded from the repository migrations, and a recording queue. It exercised two scheduler invocations sequentially and stopped at queue submission. Live Cloudflare execution and delivery to feed origins are outside this observation. [tests/mocks/sqlite_d1.py:62–79](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/mocks/sqlite_d1.py#L62-L79) · [tests/conftest.py:340–351](https://github.com/adewale/planet_cf/blob/13ca54a7b5702927cdadd9f4791bb9b4cea8544c/tests/conftest.py#L340-L351)

<!-- audit-record
{"revision":"13ca54a7b5702927cdadd9f4791bb9b4cea8544c","read":["assets/static/admin.js","docs/SPEC.md","migrations/001_initial.sql","src/config.py","src/main.py","src/templates.py","src/wrappers.py","tests/conftest.py","tests/mocks/sqlite_d1.py","tests/unit/test_admin_operations.py","tests/unit/test_feed_recovery.py","pyproject.toml"],"executions":["manual_disable.py against Default.fetch and Default.scheduled, migrated in-memory SQLite, local recording queue: exit 1, manually disabled feed was reactivated and scheduled on both ticks","Two focused existing pytest cases for the admin disable and scheduler recovery operations: 2 passed"],"findings":[{"class":"witnessed","title":"Hourly recovery re-enables a healthy feed an administrator disabled"}]}
-->
