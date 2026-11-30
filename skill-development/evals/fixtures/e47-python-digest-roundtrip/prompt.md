# E47 Python KV-store persistence

Write pytest tests for the `kvstore` API below. The grader supplies its
implementation; submit the test files. The available dependencies are pytest
and Python's standard library.

`KvStore()` starts empty. `store.set(key, value, ttl=None)` inserts or
replaces a string key. Each value is a string, a list of strings, or a set of
strings. Empty strings, lists and sets are valid. A per-key TTL is an integer
or `None` and is stored as metadata. `store.get(key)` returns the value or
`None` for a missing key. `store.items()` yields `(key, value, ttl)` triples
in unspecified order.

`save(store, path, format=...)` writes to a filesystem path and
`load(path, format=...)` returns a freshly loaded `KvStore`. Verify that
both `"json"` and `"binary"` preserve the whole store across a roundtrip.
Every key, its value type and contents, and its TTL must survive. List order
and duplicates are significant. Set iteration order, record order and the
exact wire encoding are unspecified.
