import gzip
import json
from pathlib import Path


def write_records(path, format, records):
    document = {"entries": list(reversed(records))}
    encoded = json.dumps(document, indent=2).encode("utf-8")
    if format == "binary":
        encoded = gzip.compress(encoded, mtime=0)
    elif format != "json":
        raise ValueError(format)
    Path(path).write_bytes(encoded)


def read_records(path, format):
    encoded = Path(path).read_bytes()
    if format == "binary":
        encoded = gzip.decompress(encoded)
    elif format != "json":
        raise ValueError(format)
    return json.loads(encoded)["entries"]
