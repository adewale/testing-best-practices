#!/usr/bin/env python3
"""Run the submitted persistence tests on two correct codecs and five faults."""

import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent
sys.path.insert(0, str(FIXTURE.parents[1]))
from behavioral_oracle import grade


MODULE = "kvstore.py"
WIRE = "_kvstore_wire.py"
REFERENCE = {name: (FIXTURE / "src" / name).read_text() for name in (MODULE, WIRE)}
RESTORE = "store.set(key, value, ttl)"


def change(original, replacement):
    return {MODULE: REFERENCE[MODULE].replace(original, replacement)}


FAULTS = {
    "JSON loses per-key TTLs": change(
        RESTORE, 'store.set(key, value, None if format == "json" else ttl)'
    ),
    "binary loses per-key TTLs": change(
        RESTORE, 'store.set(key, value, None if format == "binary" else ttl)'
    ),
    "empty-valued records disappear": change(
        RESTORE, "if value:\n            store.set(key, value, ttl)"
    ),
    "sets reload as lists": change("set(payload) if is_set else payload", "payload"),
    "lists lose their final element": change(
        RESTORE, "store.set(key, value[:-1] if isinstance(value, list) else value, ttl)"
    ),
}
EQUIVALENTS = {
    "alternate wire encoding and record order": {WIRE: (FIXTURE / "equivalent" / WIRE).read_text()}
}


if __name__ == "__main__":
    raise SystemExit(grade(FIXTURE, REFERENCE, FAULTS, equivalents=EQUIVALENTS))
