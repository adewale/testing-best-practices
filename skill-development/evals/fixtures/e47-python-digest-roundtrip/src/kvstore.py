from _kvstore_wire import read_records, write_records


class KvStore:
    def __init__(self):
        self._entries = {}

    def set(self, key, value, ttl=None):
        self._entries[key] = (value, ttl)

    def get(self, key):
        return self._entries.get(key, (None, None))[0]

    def items(self):
        for key, (value, ttl) in self._entries.items():
            yield key, value, ttl


def save(store, path, format):
    records = []
    for key, value, ttl in store.items():
        is_set = isinstance(value, set)
        payload = list(value) if is_set else value
        records.append((key, payload, is_set, ttl))
    write_records(path, format, records)


def load(path, format):
    store = KvStore()
    for key, payload, is_set, ttl in read_records(path, format):
        value = set(payload) if is_set else payload
        store.set(key, value, ttl)
    return store
