"""Run from the pinned planet_cf checkout with its Python test dependencies."""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from tests.conftest import (
    MockAI,
    MockEnv,
    MockQueue,
    MockRequest,
    MockVectorize,
    create_signed_session,
)
from tests.mocks.sqlite_d1 import SQLiteD1
from src.main import Default


async def main():
    database = SQLiteD1.from_migrations()
    database.insert("admins", github_username="testadmin")
    manual = database.insert("feeds", title="Manual", url="https://manual.invalid/feed")
    failed = database.insert("feeds", title="Failure", url="https://failure.invalid/feed")
    active = database.insert("feeds", title="Active", url="https://active.invalid/feed")
    queue = MockQueue()
    worker = Default()
    worker.env = MockEnv(
        DB=database,
        FEED_QUEUE=queue,
        DEAD_LETTER_QUEUE=MockQueue(),
        SEARCH_INDEX=MockVectorize(),
        AI=MockAI(),
        PLANET_URL="",  # Disable optional cache pre-warming to keep all I/O local.
    )
    session = create_signed_session()

    async def feed_list():
        request = MockRequest(url="https://planet.invalid/admin/feeds", cookies=session)
        response = await worker.fetch(request)
        assert response.status == 200
        return {
            row["id"]: [row["is_active"], row["consecutive_failures"]]
            for row in json.loads(response.body)["feeds"]
        }

    assert await feed_list() == {manual: [1, 0], failed: [1, 0], active: [1, 0]}
    response = await worker.fetch(
        MockRequest(
            url=f"https://planet.invalid/admin/feeds/{manual}/toggle",
            method="POST",
            cookies=session,
            headers={"Content-Type": "application/json"},
            json_data={"is_active": False},
        )
    )
    assert response.status == 200 and json.loads(response.body) == {"success": True}
    for _ in range(10):
        await worker._record_feed_error(failed, "HTTP 500")

    before = await feed_list()
    assert before == {manual: [0, 0], failed: [0, 10], active: [1, 0]}
    await worker.scheduled(None)
    after = await feed_list()

    def classify(messages):
        return sorted((msg["feed_id"], bool(msg.get("is_recovery_attempt"))) for msg in messages)

    first_batch = classify(queue.messages)
    first_batch_length = len(queue.messages)
    await worker.scheduled(None)
    second_batch = classify(queue.messages[first_batch_length:])
    trace = {
        "feeds": {"manually_disabled": manual, "disabled_by_failures": failed, "active": active},
        "toggle_status": response.status,
        "before_cron_active_and_failures": before,
        "after_cron_active_and_failures": after,
        "first_cron_feed_and_recovery_flag": first_batch,
        "second_cron_feed_and_recovery_flag": second_batch,
    }
    print(json.dumps(trace, sort_keys=True), flush=True)
    assert after[failed] == [1, 0] and (failed, True) in first_batch
    assert after[active] == [1, 0] and (active, False) in first_batch
    assert (failed, False) in second_batch and (active, False) in second_batch
    if after[manual] != [0, 0] or any(feed_id == manual for feed_id, _ in first_batch + second_batch):
        return "A manually disabled feed became active or was enqueued."


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
