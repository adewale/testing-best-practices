"""Materialize and verify pinned public source used by a recorded local probe."""

import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess


def git_hash(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="directory containing pinned-blobs.json")
    parser.add_argument("--from-checkout", type=Path, help="copy only digest-matching files from an existing checkout")
    args = parser.parse_args()
    root = args.evidence.resolve()
    manifest = json.loads((root / "pinned-blobs.json").read_text())
    repo, revision = manifest["repository"], manifest["revision"]
    blobs = manifest.get("blobs", manifest.get("git_blobs"))
    if not isinstance(blobs, dict) or not blobs:
        raise ValueError("expected a nonempty map of source paths to Git blob IDs")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("invalid pinned repository or revision")
    pinned = root / "pinned"
    server_tree = None
    for name, sha in blobs.items():
        leaf = PurePosixPath(name)
        if leaf.is_absolute() or ".." in leaf.parts or not re.fullmatch(r"[a-f0-9]{40}", sha):
            raise ValueError(f"invalid manifest entry: {name!r}")
        dest = pinned / leaf
        if dest.is_file() and git_hash(dest.read_bytes()) == sha:
            continue
        if args.from_checkout:
            raw = (args.from_checkout / leaf).read_bytes()
        else:
            if server_tree is None:
                remote = api(f"repos/{repo}/git/trees/{revision}?recursive=1")
                if remote.get("truncated"):
                    raise ValueError("pinned GitHub tree truncated")
                server_tree = {entry["path"]: entry["sha"] for entry in remote["tree"] if entry["type"] == "blob"}
            if server_tree.get(name) != sha:
                raise ValueError(f"{name} is not the recorded blob at {revision}")
            raw = base64.b64decode(api(f"repos/{repo}/git/blobs/{sha}")["content"])
        if git_hash(raw) != sha:
            raise ValueError(f"Git blob digest mismatch for {name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    print(f'{len(blobs)} pinned source blobs available for {repo} at {revision}')


if __name__ == "__main__":
    main()
