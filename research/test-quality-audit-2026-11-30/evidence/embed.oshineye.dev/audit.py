"""Replay the team-builder sample offline using verified source copied into a temporary directory."""

import argparse
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch


SOURCE_BLOBS = {
    "scripts/build_team_architectures.py": "c4015cb241771b58cda5d96da732363365acd0d8",
    "tests/test_build_team_architectures.py": "9b97af117b0f3ead6264ce0519e07930f3a42d20",
    "package.json": "d20c9140c9eba7968bf8e958861f7d6e49e257b3",
}
EXPECTED = {"catalog-tool": "agents", "timer-board": "voice"}
USER = "fixture"


def blob_id(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def prepare(source, dest, implementation):
    for path, expected_sha in SOURCE_BLOBS.items():
        assert blob_id((source / path).read_bytes()) == expected_sha, path
        (dest / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / path, dest / path)
    script = dest / "scripts/build_team_architectures.py"
    if implementation == "first-manifest":
        needle = "        if detect_package_primitives(parse_package_manifest(content)):\n            return entry, content\n"
        replacement = needle + "        break\n"
    elif implementation == "restore-siblings":
        needle = "    projects: list[dict] = []\n\n    for repo in repos:\n"
        replacement = (
            "    projects: list[dict] = [\n"
            '        project for project in (cache_entry or {}).get("projects", [])\n'
            '        if target_repos and project["id"] not in target_repos\n'
            "    ]\n\n    for repo in repos:\n"
        )
    else:
        return script
    code = script.read_text()
    assert code.count(needle) == 1
    script.write_text(code.replace(needle, replacement))
    return script


def fake_github(nested_path):
    contents = {
        "catalog-tool": {
            "package.json": {"name": "workspace", "private": True},
            nested_path: {"optionalDependencies": {"@cloudflare/agents": "1.0.0"}},
        },
        "timer-board": {"package.json": {"dependencies": {"@cloudflare/voice": "1.0.0"}}},
    }
    files = {}
    trees = {}
    for repo, manifests in contents.items():
        entries = []
        for path, manifest in manifests.items():
            data = json.dumps(manifest).encode()
            sha = blob_id(data)
            files[repo, sha] = base64.b64encode(data).decode()
            entries.append({"path": path, "type": "blob", "sha": sha})
        trees[repo] = {"sha": hashlib.sha1(json.dumps(entries).encode()).hexdigest(), "tree": entries}
    listing = [{"name": name, "default_branch": "main", "fork": False, "archived": False} for name in contents]
    reads = []

    def process(command, **kwargs):
        argv = shlex.split(command) if isinstance(command, str) else command
        if argv == ["gh", "auth", "status", "-h", "github.com"]:
            payload = "logged in"
        else:
            assert argv[:2] == ["gh", "api"], argv
            endpoint = argv[2]
            if endpoint == "user":
                payload = USER
            elif endpoint == "rate_limit":
                payload = json.dumps({"resources": {"core": {"remaining": 4999}}})
            elif endpoint.startswith(f"users/{USER}/repos?"):
                payload = json.dumps(listing)
            else:
                prefix, user, repo, api, kind, key = endpoint.split("/")
                assert (prefix, user, api) == ("repos", USER, "git")
                if kind == "trees" and key == "main?recursive=1":
                    payload = json.dumps(trees[repo])
                elif kind == "blobs":
                    payload = files[repo, key]
                    reads.append(repo)
                else:
                    raise AssertionError(endpoint)
        return subprocess.CompletedProcess(command, 0, payload, "")

    return process, reads


def run_builder(builder, args, provider):
    process, reads = provider
    reads.clear()
    with patch.object(builder, "TEAM", [(USER, "Fixture")]), patch.object(builder.subprocess, "run", process):
        builder.main(args)
    cache = json.loads(builder.CACHE_FILE.read_text())[USER]
    # Interpret the actual generated module. Timestamps, layout, and ordering are immaterial.
    js = """
      import { pathToFileURL } from 'node:url';
      const {TEAM_REGISTRY} = await import(pathToFileURL(process.argv[1]));
      console.log(JSON.stringify(TEAM_REGISTRY.fixture));
    """
    generated = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", js, str(builder.OUTPUT)], text=True
    ))

    def products(projects):
        return {project["id"]: sorted(node["primitive"] for node in project["nodes"]) for project in projects}

    observed = {
        "args": args,
        "cache": products(cache["projects"]),
        "registry": products(generated["projects"]),
        "totals": [cache["totalFound"], generated["totalDiscovered"]],
        "included_snapshots": sorted(name for name, snapshot in cache["repoSnapshots"].items() if snapshot["included"]),
        "blob_reads": list(reads),
    }
    print(json.dumps(observed, sort_keys=True), flush=True)
    return observed


def expect_projects(observed):
    for name in ("cache", "registry"):
        projects = observed[name]
        if projects.keys() != EXPECTED.keys() or any(product not in projects[repo] for repo, product in EXPECTED.items()):
            raise AssertionError(f"{name}: expected each of {EXPECTED}, got {projects}")
    assert observed["totals"] == [2, 2], observed
    assert observed["included_snapshots"] == sorted(EXPECTED), observed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("case", choices=["native", "full", "alternate", "filtered"])
    parser.add_argument("implementation", choices=["pinned", "first-manifest", "restore-siblings"])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        script = prepare(args.source, work, args.implementation)
        if args.case == "native":
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", npm_config_cache=str(work / ".npm"),
                       npm_config_offline="true", npm_config_update_notifier="false")
            return subprocess.run(["npm", "run", "test:py"], cwd=work, env=env).returncode
        spec = importlib.util.spec_from_file_location("team_builder", script)
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        nested_path = "packages/worker/package.json" if args.case == "alternate" else "apps/server/package.json"
        provider = fake_github(nested_path)
        expect_projects(run_builder(builder, ["--refresh"], provider))
        if args.case == "filtered":
            observed = run_builder(builder, ["--refresh", "--repos", "fixture/timer-board"], provider)
            # Observe the next invocation, which reloads the previously saved complete list.
            reloaded = run_builder(builder, [], provider)
            expect_projects(observed)
            expect_projects(reloaded)
        return 0


if __name__ == "__main__":
    sys.exit(main())
