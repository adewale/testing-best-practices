"""Recreate the source used for one working-tree review from a public base commit and delta."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent


def run(*args, cwd=None):
    return subprocess.check_output(["git", *map(str, args)], cwd=cwd, text=True).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("version", choices=["candidate", "followup"])
    p.add_argument("destination", type=Path, help="new checkout directory")
    p.add_argument("--base-repo", type=Path, help="existing testing-best-practices clone with the public base commit")
    args = p.parse_args()
    version = ROOT / args.version
    info = json.loads((version / "version.json").read_text())
    manifest = version / "source-manifest.json"
    patch = version / "source.patch"
    for f, key in [(manifest, "source_manifest_sha256"), (patch, "patch_sha256")]:
        if hashlib.sha256(f.read_bytes()).hexdigest() != info[key]:
            raise ValueError(f"unexpected digest: {f.name}")
    dest = args.destination.resolve()
    if dest.exists():
        p.error("choose a new destination directory")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=dest.parent, prefix=".restore-snapshot-"))
    try:
        if args.base_repo:
            run("clone", "--quiet", "--no-checkout", "--shared", args.base_repo.resolve(), tmp)
        else:
            run("init", "--quiet", cwd=tmp)
            remote = f'https://github.com/{info["repository"]}.git'
            run("fetch", "--quiet", "--depth=1", remote, info["restoration_base"], cwd=tmp)
        run("checkout", "--quiet", "--detach", info["restoration_base"], cwd=tmp)
        if patch.stat().st_size:
            run("apply", "--binary", "--whitespace=nowarn", "-p1", patch, cwd=tmp)
        records = json.loads(manifest.read_text())["sha256_by_path"]
        for name, digest in records.items():
            f = tmp / name
            raw = os.readlink(f).encode() if f.is_symlink() else f.read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f"restoration digest mismatch: {name}")
        tmp.rename(dest)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    print(f'{info["scope"]} restored and {len(records)} file digests verified in {dest}')


if __name__ == "__main__":
    main()
