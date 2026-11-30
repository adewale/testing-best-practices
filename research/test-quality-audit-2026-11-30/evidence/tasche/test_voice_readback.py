"""Audit witness for the two supported settings choices and their durable state."""

from src.preferences.routes import router
from tests.conftest import MockEnv, USER_DATA, make_test_helpers
from tests.sqlite_d1 import SqliteD1


async def test_voice_readback():
    db = SqliteD1()
    db.insert("users", id=USER_DATA["user_id"], username="reader")
    _, authenticated_client = make_test_helpers((router, "/api/preferences"))
    client, _ = await authenticated_client(MockEnv(db=db))
    with client:
        initial = client.get("/api/preferences")
        print(f"initial GET {initial.status_code} {initial.json()}")
        assert initial.status_code == 200
        assert initial.json() == {"tts_voice": "athena"}
        for voice in ("orion", "athena"):
            change = client.patch("/api/preferences", json={"tts_voice": voice})
            readback = client.get("/api/preferences")
            print(f"PATCH {voice} {change.status_code} {change.json()} -> GET {readback.status_code} {readback.json()}")
            assert change.status_code == 200
            assert change.json() == {"tts_voice": voice}
            assert readback.status_code == 200
            assert readback.json() == {"tts_voice": voice}
