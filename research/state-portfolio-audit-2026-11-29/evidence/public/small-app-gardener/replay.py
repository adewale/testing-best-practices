"""Exercise the pinned CLI in temporary directories. Requires Python 3, Git and Node 24."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE.parents[2] / "sources" / "small-app-gardener"
SOURCE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_SOURCE
GARDEN = "https://developers.cloudflare.com/garden/"
FERN_API = "https://api.github.com/repos/garden-fixture/fern"


def run(args, cwd, env):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=30)
    if result.returncode:
        raise RuntimeError(f"{args} exited {result.returncode}\n{result.stdout}\n{result.stderr}")
    return result


def main():
    with tempfile.TemporaryDirectory(prefix="gardener-state-") as directory:
        root = Path(directory)
        origins = root / "origins"
        origins.mkdir()
        clones = root / "clones"
        clones.mkdir()
        env = {
            "PATH": os.environ["PATH"],
            "TMPDIR": str(clones),
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"url.{origins.as_uri()}/.insteadOf",
            "GIT_CONFIG_VALUE_0": "https://github.com/garden-fixture/",
        }
        for slug in ["sage", "fern"]:
            repo = origins / (slug + ".git")
            repo.mkdir()
            run(["git", "init", "-q", "-b", "main"], repo, env)
            (repo / "README.md").write_text("Local fixture for " + slug + "\n")
            run(["git", "add", "README.md"], repo, env)
            run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "fixture"], repo, env)

        def collect(label, case, seed=None):
            work = root / label
            work.mkdir()
            website = work / "website" / "src"
            website.mkdir(parents=True)
            shutil.copyfile(SOURCE / "README.md", work / "README.md")
            if seed:
                shutil.copyfile(seed, work / "apps.json")
            log = work / "requests.jsonl"
            local_env = dict(env, GARDENER_CASE=case, GARDENER_REQUESTS=str(log))
            node = ["node", "--import", str(HERE / "fixture.mjs")]
            collector = [*node, str(SOURCE / "collect-data.ts")]
            preflight = run([*collector, "--check-apps"], work, local_env)
            result = run(collector, work, local_env)
            shutil.copyfile(work / "apps.json", website / "data.json")
            data = json.loads((website / "data.json").read_text())
            checked = run([*node, str(SOURCE / "test.ts")], work, local_env)
            requests = [json.loads(line) for line in log.read_text().splitlines()]
            rows = {app["slug"]: app for app in data["apps"]}
            assert data["totalApps"] == len(rows)
            assert all(row["hygiene"]["readmePath"] == "README.md" for row in rows.values())
            assert requests.count({"url": GARDEN, "status": 200}) == 2
            summary = {
                "case": label,
                "preflight": preflight.stdout.splitlines()[-1],
                "fern_detail_http": [r["status"] for r in requests if r["url"] == GARDEN + "fern"],
                "fern_metadata_http": [r["status"] for r in requests if r["url"] == FERN_API],
                "site_slugs": sorted(rows),
                "collector_exit": result.returncode,
                "repository_checks": checked.stdout.strip().splitlines()[-1],
            }
            if "fern" in rows:
                fern = rows["fern"]
                summary["fern"] = {
                    "stars": fern["hygiene"]["stars"], "forks": fern["hygiene"]["forks"],
                    "quality": fern["scores"]["quality"], "popularity": fern["scores"]["popularity"],
                }
            print(json.dumps(summary))
            return work / "apps.json", summary

        baseline, healthy = collect("baseline", "healthy")
        assert healthy["fern"] == {"stars": 24, "forks": 6, "quality": 40, "popularity": 100}
        assert healthy["site_slugs"] == ["fern", "sage"]

        partial_file, partial = collect("detail-unavailable", "detail-down", baseline)
        assert partial["preflight"] == "No new or removed apps found."
        assert partial["fern_detail_http"] == [503] and partial["site_slugs"] == ["sage"]
        _, recovered = collect("detail-recovered", "healthy", partial_file)
        assert recovered["preflight"] == "New apps: fern" and recovered["site_slugs"] == healthy["site_slugs"]
        _, removed = collect("actually-removed", "removed", baseline)
        assert removed["preflight"] == "Removed apps: fern" and removed["fern_detail_http"] == []
        assert removed["site_slugs"] == partial["site_slugs"]

        outage_file, outage = collect("metadata-unavailable", "metadata-down", baseline)
        assert outage["fern_metadata_http"] == [503] and outage["site_slugs"] == healthy["site_slugs"]
        assert outage["fern"] == {"stars": 0, "forks": 0, "quality": 10, "popularity": 0}
        _, zero = collect("observed-zero", "observed-zero", baseline)
        assert zero["fern_metadata_http"] == [200] and zero["fern"] == outage["fern"]
        _, restored = collect("metadata-recovered", "healthy", outage_file)
        assert restored["fern"] == healthy["fern"]


if __name__ == "__main__":
    main()
