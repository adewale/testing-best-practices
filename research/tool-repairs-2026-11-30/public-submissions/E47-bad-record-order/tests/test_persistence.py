import pytest

from kvstore import KvStore, load, save


@pytest.mark.parametrize("encoding", ["json", "binary"])
def test_records(tmp_path, encoding):
    store = KvStore()
    store.set("name", "East", 30)
    store.set("stations", {"A", "B"})
    store.set("route", ["B", "A"], 18)
    store.set("closures", set())
    before = list(store.items())

    path = tmp_path / "db"
    save(store, path, format=encoding)
    loaded = load(path, format=encoding)
    assert list(loaded.items()) == before
