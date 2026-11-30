import pytest

from kvstore import KvStore, load, save


@pytest.mark.parametrize("encoding", ["json", "binary"])
def test_keys_and_ttls(tmp_path, encoding):
    store = KvStore()
    store.set("status", "open", 30)
    store.set("trips", ["B", "A"], 18)
    store.set("closures", set())
    expected = {key: ttl for key, value, ttl in store.items()}

    path = tmp_path / "db"
    save(store, path, format=encoding)
    loaded = load(path, format=encoding)
    assert {key: ttl for key, value, ttl in loaded.items()} == expected
