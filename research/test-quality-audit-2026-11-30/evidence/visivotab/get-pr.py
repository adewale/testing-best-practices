"""Materialize only the Git blobs used by the offline PR #1 trials."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys

TIP = "52b668c470a1addcab913057bd2dd5daa0335b8a"
TREE = "9bc88d336b90f8459ee9032c9a946a0c8d062659"
PATHS = ("manifest.json", "README", "background.js", "flickrset.html", "flickrset.js",
         "src/newtab.js", "src/photo-cache.js", "package.json", "vitest.config.js",
         "test/builders.js", "test/fixtures/flickr-api.js", "test/newtab.test.js",
         "test/photo-cache.test.js")


def get(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", "repos/adewale/visivotab/" + endpoint]))


target = Path(sys.argv[1])
commit = get("git/commits/" + TIP)
assert commit["sha"] == TIP and commit["tree"]["sha"] == TREE
tree = get("git/trees/" + TREE + "?recursive=1")
assert tree["sha"] == TREE and not tree["truncated"]
items = {item["path"]: item for item in tree["tree"]}
for name in PATHS:
    item = items[name]
    data = get("git/blobs/" + item["sha"])
    content = base64.b64decode(data["content"])
    digest = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
    assert digest == item["sha"] == data["sha"] and len(content) == item["size"]
    dest = target / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(content)
    print(digest, name)
