"""Offline audit of citation provenance. Run each scenario separately with Python 3."""

import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[3] / "sources/cfdoctor"
URL = "https://developers.cloudflare.com/workflows/reference/pricing/"
# The same link is present in these six independently inspected repository files.
EXPECTED = {
    "evals/link-check-policy.json",
    "research/web-refresh-2026-07-11.md",
    "skills/cloudflare-doctor/references/official-source-map.md",
    "skills/cloudflare-doctor/references/performance-and-reliability.md",
    "skills/cloudflare-doctor/references/pricing-source-bundles.md",
    "skills/cloudflare-doctor/references/recommendation-provenance.md",
}


def run(mode):
    with tempfile.TemporaryDirectory(prefix="cfdoctor-citation-") as tmp:
        root = Path(tmp) / "repo"
        shutil.copytree(SOURCE, root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        script = root / "scripts/check_links.py"
        edits = {
            "fault": ("if rel not in found[url]:", "if not found[url]:"),
            "report-fault": ('rec["files"] = urls[rec["url"]]', 'rec["files"] = urls[rec["url"]][:1]'),
            "keeper-control": ("found[url].append(rel)", "found[url].append(Path(rel).name)"),
        }
        if mode in edits:
            original = script.read_text()
            before, after = edits[mode]
            assert original.count(before) == 1
            script.write_text(original.replace(before, after))
        if mode == "allowed":
            path = root / "research/web-refresh-2026-07-11.md"
            with path.open("a") as stream:
                stream.write(f"\nWorkflow pricing is also cited here: {URL}\n")

        args = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests",
                "-p", "test_check_links.py", "-v"]
        proc = subprocess.run(args, cwd=root, capture_output=True, text=True)
        print("native:", " ".join(args), "in temporary copy of pinned sources")
        # A failing unittest assertion can print the citation inventory. Retain
        # its test name and the relevant assertion, without the unrelated paths.
        for line in proc.stderr.splitlines():
            if len(line) < 440:
                print(line)
        print(f"native exit = {proc.returncode}")
        if mode == "keeper-control":
            return proc.returncode

        spec = importlib.util.spec_from_file_location("check_links_audit_copy", script)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        report = Path(tmp) / "report.json"
        cli = ["--root", str(root), "--json", str(report)]
        requested = []

        def respond(url, method):
            requested.append((url, method))
            return 200, url, False

        with patch.object(module, "_request", new=respond), contextlib.redirect_stdout(io.StringIO()):
            native_exit = module.main(cli)
        result = json.loads(report.read_text())
        rows = [r for r in result["results"] if r["url"] == URL]
        paths = rows[0]["files"] if len(rows) == 1 else []
        requests = sum(url == URL for url, _ in requested)
        print(f"main --root <copy> --json <report> exit = {native_exit}; transport = fixed local 200")
        print(f"report total = {result['total']}; rows for selected URL = {len(rows)}; selected requests = {requests}")
        print(f"expected six citing paths; reported {len(paths)}: {json.dumps(sorted(paths))}")
        success = (proc.returncode == native_exit == 0 and len(rows) == requests == 1
                   and len(paths) == len(EXPECTED) and set(paths) == EXPECTED)
        print(f"independent source-membership check = {'PASS' if success else 'FAIL'}")
        return 0 if success else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["baseline", "fault", "report-fault", "allowed", "keeper-control"])
    sys.exit(run(parser.parse_args().mode))
