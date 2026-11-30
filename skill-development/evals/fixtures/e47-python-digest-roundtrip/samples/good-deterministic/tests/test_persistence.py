from copy import deepcopy

from kvstore import KvStore, load, save


def check_roundtrip(path, encoding):
    expected = {
        "station": ("east", None),
        "route": (["B", "A", "B"], 18),
        "platforms": ({"north", "south"}, 60),
        "note": ("", 4),
        "departures": ([], None),
        "closures": (set(), None),
    }
    store = KvStore()
    for key, (value, ttl) in expected.items():
        store.set(key, deepcopy(value), ttl)
    save(store, path, format=encoding)
    loaded = load(path, format=encoding)
    assert {key: (value, ttl) for key, value, ttl in loaded.items()} == expected


def test_json(tmp_path):
    check_roundtrip(tmp_path / "db", "json")


def test_binary(tmp_path):
    check_roundtrip(tmp_path / "db", "binary")
