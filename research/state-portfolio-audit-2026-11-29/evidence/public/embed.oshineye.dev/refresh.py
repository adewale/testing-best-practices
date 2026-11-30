"""Replay ordinary team-architecture builds with local synthetic GitHub responses."""

import base64
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


source = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(source / "scripts"))
import build_team_architectures as builder


def git_id(kind, content):
    return hashlib.sha1(f"{kind} {len(content)}\0".encode() + content).hexdigest()


class LocalGitHub:
    def __init__(self):
        self.versions = {"orchard": 1, "harbor": 1}
        self.unavailable = set()
        self.blob_reads = []

    def run(self, command, **kwargs):
        args = shlex.split(command) if isinstance(command, str) else command
        if args == ["gh", "auth", "status", "-h", "github.com"]:
            return subprocess.CompletedProcess(args, 0, "", "")
        assert args[:2] == ["gh", "api"], args
        path = args[2].split("?")[0]
        if path == "user":
            stdout = "fixture-user"
        elif path == "rate_limit":
            stdout = json.dumps({"resources": {"core": {"remaining": 1000}}})
        elif path == "users/fixture-user/repos":
            stdout = json.dumps([{"name": name, "default_branch": "main"} for name in self.versions])
        else:
            owner, username, name, git, kind, ref = path.split("/")
            assert (owner, username, git) == ("repos", "fixture-user", "git")
            package = json.dumps({
                "name": name, "version": f"1.0.{self.versions[name]}",
                "dependencies": {"@cloudflare/agents": "1.0.0"},
            }).encode()
            blob = git_id("blob", package)
            tree = git_id("tree", b"100644 package.json\0" + bytes.fromhex(blob))
            if kind == "trees" and ref == "main":
                stdout = json.dumps({"sha": tree, "truncated": False, "tree": [
                    {"type": "blob", "path": "package.json", "sha": blob},
                ]})
            else:
                assert (kind, ref) == ("blobs", blob), args
                if name in self.unavailable:
                    self.blob_reads.append([name, 503])
                    return subprocess.CompletedProcess(args, 1, "", "gh: Service Unavailable (HTTP 503)")
                self.blob_reads.append([name, 200])
                stdout = base64.b64encode(package).decode()
        return subprocess.CompletedProcess(args, 0, stdout, "")


def run_build(label, flags, fixture):
    fixture.blob_reads.clear()
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            builder.main(flags)
            outcome = "returned"
        except builder.GitHubApiError as exc:
            outcome = str(exc)
    # These are the persisted artefacts from the real writer.
    cache = json.loads(builder.CACHE_FILE.read_text())["fixture-user"]
    emitted = builder.OUTPUT.read_text()
    row = {
        "step": label, "result": outcome,
        "published": sorted(re.findall(r'^\s*id: "([^"]+)",$', emitted, re.MULTILINE)),
        "cachedProjects": sorted(project["id"] for project in cache["projects"]),
        "totalFound": cache["totalFound"],
        "included": {k: v["included"] for k, v in sorted(cache["repoSnapshots"].items())},
        "orchardTree": cache["repoSnapshots"]["orchard"]["treeSha"],
        "blobReads": fixture.blob_reads.copy(),
    }
    print(json.dumps(row))
    return row


def complete(row):
    expected = ["harbor", "orchard"]
    return row["published"] == row["cachedProjects"] == expected and row["totalFound"] == len(expected)


with TemporaryDirectory() as temp:
    root = Path(temp)
    fixture = LocalGitHub()
    with (
        patch.multiple(builder, PROJECT_ROOT=root, CACHE_FILE=root / "data/cache.json",
                       OUTPUT=root / "src/team-data.ts", TEAM=[("fixture-user", "Fixture")]),
        patch.object(builder.subprocess, "run", side_effect=fixture.run),
        patch.object(builder.time, "sleep"),
    ):
        baseline = run_build("full refresh", ["--refresh"], fixture)
        partial = run_build("refresh orchard", ["--refresh", "--repos", "fixture-user/orchard"], fixture)
        reload = run_build("ordinary cached build", [], fixture)
        restored = run_build("unfiltered refresh", ["--refresh"], fixture)
        fixture.versions["orchard"] = 2
        fixture.unavailable.add("orchard")
        failure = run_build("new tree, manifest unavailable", ["--refresh"], fixture)
        fixture.unavailable.clear()
        retried = run_build("same tree, manifest available", ["--refresh"], fixture)
        forced = run_build("forced refresh, manifest available", ["--force-refresh"], fixture)

assert all(complete(row) for row in (baseline, restored, forced)), "valid controls failed"
assert restored["orchardTree"] != forced["orchardTree"], "fixture tree did not advance"
selective_pass = complete(partial) and complete(reload)
recovery_pass = complete(retried)
print("Targeted refresh preserves unselected projects:", "PASS" if selective_pass else "FAIL")
print("Ordinary refresh recovers when the manifest becomes available:", "PASS" if recovery_pass else "FAIL")
sys.exit(0 if selective_pass and recovery_pass else 1)
