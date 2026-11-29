"""Fetch one source checkout at the exact public revision in the portfolio manifest."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name", help="public repository name in reports/public/portfolio.json")
    p.add_argument("--to", type=Path, help="new checkout directory, default sources/NAME under the audit root")
    args = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    manifest = json.loads((root / "reports/public/portfolio.json").read_text())
    repos = {r["name"]: r for r in manifest["audited"] if not r["private"]}
    repo = repos[args.name]
    revision = repo["revision"]
    dest = (args.to or root / "sources" / args.name).resolve()
    if dest.exists():
        if (dest / ".git").exists() and git("rev-parse", "HEAD", cwd=dest) == revision and not git("status", "--porcelain", cwd=dest):
            print(dest)
            return
        p.error(f"{dest} already exists; choose a new directory using --to")
    dest.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(dir=dest.parent, prefix=".fetch-source-"))
    try:
        git("init", "--quiet", cwd=temporary)
        git("remote", "add", "origin", f'https://github.com/{repo["repository"]}.git', cwd=temporary)
        git("-c", "advice.detachedHead=false", "fetch", "--quiet", "--depth=1", "origin", revision, cwd=temporary)
        if git("rev-parse", "FETCH_HEAD", cwd=temporary) != revision:
            raise ValueError("downloaded revision differs from the recorded commit")
        git("checkout", "--quiet", "--detach", revision, cwd=temporary)
        temporary.rename(dest)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    print(f'{repo["repository"]}@{revision} in {dest}')


if __name__ == "__main__":
    main()
