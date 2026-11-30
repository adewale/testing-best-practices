import json
import zlib
from pathlib import Path


def write_records(path, format, records):
    encoded = json.dumps(records).encode("utf-8")
    if format == "binary":
        encoded = zlib.compress(encoded)
    elif format != "json":
        raise ValueError(format)
    Path(path).write_bytes(encoded)


def read_records(path, format):
    encoded = Path(path).read_bytes()
    if format == "binary":
        encoded = zlib.decompress(encoded)
    elif format != "json":
        raise ValueError(format)
    return json.loads(encoded)
