"""Local audit fixture. The operator's retention policy deletes strictly older entries."""

from datetime import datetime, timezone
from unittest.mock import patch

import feedparser
import pytest

from src.main import Default
from tests.mocks.sqlite_d1 import SQLiteD1
from tests.unit.test_retention_policy import MockRetentionEnv, MockVectorize


class FixedClock(datetime):
    @classmethod
    def now(cls, tz=None):
        moment = cls(2026, 3, 17, 12, tzinfo=timezone.utc)
        return moment.astimezone(tz) if tz is not None else moment.replace(tzinfo=None)


@pytest.mark.asyncio
@pytest.mark.parametrize("sqlite_text", [False, True], ids=["rss-writer", "sqlite-datetime"])
async def test_strict_30_day_cutoff_for_ingested_rss_dates(sqlite_text):
    feeds = [
        ("day-before", "Sat, 14 Feb 2026 12:00:00 GMT"),
        ("second-before", "Sun, 15 Feb 2026 11:59:59 GMT"),
        ("at-cutoff", "Sun, 15 Feb 2026 12:00:00 GMT"),
        ("second-after", "Sun, 15 Feb 2026 12:00:01 GMT"),
    ]
    items = "".join(
        f'<item><guid isPermaLink="false">{label}</guid><title>{label}</title>'
        f"<pubDate>{published}</pubDate></item>"
        for label, published in feeds
    )
    document = f'<rss version="2.0"><channel><title>Dates</title>{items}</channel></rss>'
    parsed = feedparser.parse(document.encode("utf-8"))
    assert not parsed.bozo and len(parsed.entries) == 4

    db = SQLiteD1.from_migrations()
    feed_id = db.insert("feeds", url="https://example.test/rss")
    index = MockVectorize()
    env = MockRetentionEnv(search_index=index, retention_days="30", max_entries_per_feed="25")
    env.DB = db
    worker = Default()
    worker.env = env
    try:
        with patch("src.main.datetime", FixedClock):
            for entry in parsed.entries:
                await worker._upsert_entry(feed_id, dict(entry))
            if sqlite_text:
                # SQLite's CURRENT_TIMESTAMP fallback uses this space-separated
                # representation. Keep every input instant and row ID fixed.
                with db.conn:
                    db.conn.execute("UPDATE entries SET published_at = datetime(published_at)")
            before = db.rows("SELECT id, guid, published_at FROM entries ORDER BY id")
            assert {row["guid"] for row in before} == {label for label, _ in feeds}
            stats = await worker._apply_retention_policy()
        by_id = {str(row["id"]): row["guid"] for row in before}
        surviving = [row["guid"] for row in db.rows("SELECT guid FROM entries ORDER BY id")]
        deleted_vectors = [by_id[item] for batch in index.deleted_ids for item in batch]
        print("ingested:", [(row["guid"], row["published_at"]) for row in before])
        print("surviving:", surviving)
        print("vector delete requests:", deleted_vectors, "entries_deleted:", stats["entries_deleted"])
        assert set(surviving) == {"at-cutoff", "second-after"}
        assert set(deleted_vectors) == {"day-before", "second-before"}
        assert stats["entries_deleted"] == stats["vectors_deleted"] == 2
    finally:
        db.conn.close()
