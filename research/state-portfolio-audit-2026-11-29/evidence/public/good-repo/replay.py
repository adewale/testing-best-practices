"""Run the pinned owner-audit CLI against a local stand-in for `gh api`."""

import base64
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import tempfile


SOURCE = Path(__file__).resolve().parents[3] / "sources" / "good-repo"
CLI = SOURCE / "skills/good-repo/scripts/audit-github-owner.py"
README = SOURCE / "evals/fixtures/homepage-missing/README.md"
FIRST = "users/example/repos?per_page=100&page=1"
SECOND = "users/example/repos?per_page=100&page=2"
REPO = "repos/example/example-app"
UPDATED_AT = datetime.now(timezone.utc).isoformat()


def fixture(case):
    if case == "empty owner":
        return {FIRST: [0, []]}

    root = [".github", "LICENSE", "CONTRIBUTING.md", "CHANGELOG.md", "docs", "src", "tests", "pyproject.toml"]
    meta = {
        "name": "example-app",
        "description": "An example application",
        "updated_at": UPDATED_AT,
        "homepage": "https://example-app.workers.dev/",
        "license": {"spdx_id": "MIT"},
        "topics": ["example"],
        "fork": False,
        "archived": False,
        "has_wiki": False,
    }
    if case == "README absent":
        readme = [1, "gh: Not Found (HTTP 404)"]
        profile_readme = None
    else:
        root.append("README.md")
        profile_readme = {"html_url": "https://github.com/example/example-app/blob/main/README.md"}
        readme = [0, {"encoding": "base64", "content": base64.b64encode(README.read_bytes()).decode()}]
        if case == "README unavailable":
            readme = [1, "gh: Service Unavailable (HTTP 503)"]

    return {
        FIRST: [0, [meta]],
        SECOND: [0, []],
        f"{REPO}/contents": [0, [{"name": name} for name in root]],
        f"{REPO}/readme": readme,
        f"{REPO}/community/profile": [0, {"files": {"readme": profile_readme}}],
        f"{REPO}/contents/.github/workflows": [0, [{"name": "ci.yml"}]],
    }


def run(case, work):
    endpoints = fixture(case)
    (work / "endpoints.json").write_text(json.dumps(endpoints))
    (work / "calls.txt").write_text("")
    report = work / (case + ".md")
    env = {**os.environ, "PATH": str(work) + os.pathsep + os.environ["PATH"]}
    result = subprocess.run(
        [sys.executable, "-B", str(CLI), "example", "--output", str(report)],
        cwd=work, env=env, capture_output=True, text=True, timeout=20,
    )
    calls = (work / "calls.txt").read_text().splitlines()
    assert calls == list(endpoints), calls
    if case == "empty owner":
        assert result.returncode != 0 and not report.exists()
        assert "IndexError: list index out of range" in result.stderr
        print(f"{case}: calls={len(calls)}, CLI exit={result.returncode}, wrote report={report.exists()}, {result.stderr.splitlines()[-1]}")
        return None

    assert result.returncode == 0 and report.exists(), result.stderr
    row = next(line for line in report.read_text().splitlines() if line.startswith("| [`example-app`]"))
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    readme_present = any(item["name"] == "README.md" for item in endpoints[f"{REPO}/contents"][1])
    print(f"{case}: calls={len(calls)}, root lists README.md={readme_present}, CLI exit={result.returncode}")
    print(row)
    return int(cells[2]), cells[4], cells[6]


def main():
    with tempfile.TemporaryDirectory(prefix="good-repo-audit-") as directory:
        work = Path(directory)
        fake = work / "gh"
        fake.write_text(f"#!{sys.executable}\n" + '''import json, sys
from pathlib import Path
assert len(sys.argv) == 3 and sys.argv[1] == "api", sys.argv
path = sys.argv[2]
with Path("calls.txt").open("a") as calls:
    print(path, file=calls)
status, body = json.loads(Path("endpoints.json").read_text())[path]
if status:
    print(body, file=sys.stderr)
else:
    print(json.dumps(body))
raise SystemExit(status)
''')
        fake.chmod(0o700)
        present = run("README present", work)
        unavailable = run("README unavailable", work)
        absent = run("README absent", work)
        assert unavailable == absent
        assert unavailable[0] < present[0]
        assert "Add a README" in unavailable[2] and "Add a README" not in present[2]
        run("empty owner", work)


if __name__ == "__main__":
    main()
