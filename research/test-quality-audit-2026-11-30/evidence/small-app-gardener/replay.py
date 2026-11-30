"""Run one offline trial. Override GARDEN_AUDIT_SOURCE and GARDEN_AUDIT_MODULES to use another pinned checkout and existing locked installation."""

import argparse
from collections import Counter
import json
import os
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SOURCE = Path(os.environ.get("GARDEN_AUDIT_SOURCE", Path(__file__).resolve().parents[3] / "sources" / "small-app-gardener"))
MODULES = Path(os.environ.get("GARDEN_AUDIT_MODULES", "/tmp/sa-gardener-audit-re5blk7i/node_modules"))
COPIED = (
    "apps.json", "README.md", "package.json", "package-lock.json", "test.ts", "schema.ts",
    "collect-data.ts", "website/src/lib/scores.ts", "website/src/data.json",
)
PAGES = {
    "normal": """<main><a href="/garden/fern">Fern</a><a href="/garden/moss">Moss</a></main>""",
    "mixed": """<main><a href="/garden/fern">Fern</a><a href='/garden/moss'>Moss</a></main>""",
    "reordered": """<main><a title="Moss" href="/garden/moss">Moss</a>
                       <a title="Fern" href="/garden/fern">Fern</a></main>""",
    "removed": """<main><a href="/garden/fern">Fern</a></main>""",
}
FETCH = """import { readFileSync } from 'node:fs';
globalThis.fetch = async input => {
  const url = String(input);
  if (url === 'https://developers.cloudflare.com/garden/') {
    return new Response(readFileSync(process.env.GARDEN_INPUT, 'utf8'));
  }
  const detail = url.match(/^https:\\/\\/developers\\.cloudflare\\.com\\/garden\\/(fern|moss)$/);
  if (detail) {
    const slug = detail[1];
    const d1 = slug === 'fern' ? '<a href="?platform=D1">D1</a>' : '';
    return new Response(`<h1>${slug}</h1><a href="https://github.com/fixture-owner/${slug}">Source</a>${d1}`);
  }
  if (/^https:\\/\\/api\\.github\\.com\\/repos\\/fixture-owner\\/(fern|moss)$/.test(url)) {
    return Response.json({description:"Garden fixture",homepage:null,license:null,stargazers_count:0,forks_count:0});
  }
  throw new Error('unexpected fixture request: ' + url);
};
"""


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.slugs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.slugs.append(dict(attrs)["href"].removeprefix("/garden/"))


def cmd(argv, cwd, env, *, verbose=True):
    result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=35)
    if verbose or result.returncode:
        print("$", " ".join(str(part) for part in argv), flush=True)
        print((result.stdout + result.stderr).rstrip(), flush=True)
        print("exit =", result.returncode, flush=True)
    return result.returncode


def apply_scratch_repair(target):
    path = target / "collect-data.ts"
    content = path.read_text()
    old_regex = r'''const appLinkRegex = /href="\/garden\/([^"\/]+)"/g;'''
    new_regex = r'''const appLinkRegex = /href=(["'])\/garden\/([^"'\/]+)\1/g;'''
    old_slug = "const slug = match[1];"
    assert content.count(old_regex) == 1
    assert content.count(old_slug) == 1
    path.write_text(content.replace(old_regex, new_regex).replace(old_slug, "const slug = match[2];"))


def trial(mode, root):
    target = root / "checkout"
    for name in COPIED:
        out = target / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, out)
    lock = json.loads((target / "package-lock.json").read_text())["packages"]
    installed = json.loads((MODULES / ".package-lock.json").read_text())["packages"]
    assert all(lock[k]["version"] == row["version"] and lock[k]["integrity"] == row["integrity"]
               for k, row in installed.items() if k)
    assert installed["node_modules/tsx"]["version"] == "4.21.0"
    shutil.copytree(MODULES, target / "node_modules", symlinks=True)
    for path in (target / "node_modules").rglob("*"):
        if path.is_symlink():
            assert path.resolve().is_relative_to(target)
    tmp = root / "tmp"
    tmp.mkdir()
    env = {**os.environ, "TMPDIR": str(tmp), "npm_config_cache": str(root / "npm-cache"),
           "npm_config_offline": "true", "npm_config_audit": "false", "npm_config_fund": "false",
           "npm_config_update_notifier": "false", "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_ALLOW_PROTOCOL": "file", "TSX_DISABLE_CACHE": "1"}
    env.pop("GITHUB_TOKEN", None)
    if mode == "frozen":
        print("Verified baseline: committed root and site each have",
              [json.loads((target / p).read_text())["totalApps"] for p in ("apps.json", "website/src/data.json")], flush=True)
        return cmd(["npm", "test"], target, env)

    # The collector clones two fixture URLs. Both use real local Git via per-trial path rewriting.
    repo = root / "repo"
    repo.mkdir()
    for argv in (["git", "init", "-q"], ["git", "-c", "user.name=Fixture",
                "-c", "user.email=fixture@example.com", "commit", "-q", "--allow-empty", "-m", "fixture"]):
        if cmd(argv, repo, env, verbose=False):
            raise RuntimeError("could not set up local Git fixture")
    env["GIT_CONFIG_COUNT"] = "2"
    for index, slug in enumerate(("fern", "moss")):
        env[f"GIT_CONFIG_KEY_{index}"] = f"url.{repo.as_uri()}.insteadOf"
        env[f"GIT_CONFIG_VALUE_{index}"] = f"https://github.com/fixture-owner/{slug}.git"
    page = root / "page.html"
    fetch_fixture = root / "fixture.mjs"
    fetch_fixture.write_text(FETCH)
    env.update(GARDEN_INPUT=str(page), NODE_OPTIONS="--import=" + fetch_fixture.as_uri())
    page.write_text(PAGES["normal"])
    if cmd(["npm", "run", "collect"], target, env, verbose=False):
        raise RuntimeError("initial collection failed")
    snapshots = ("apps.json", "website/src/data.json")

    def row_ids(name):
        return sorted(app["slug"] for app in json.loads((target / name).read_text())["apps"])

    assert all(row_ids(path) == ["fern", "moss"] for path in snapshots)
    print("Seeded root and website through npm run collect:", row_ids("apps.json"), flush=True)
    if mode == "repaired":
        apply_scratch_repair(target)
    if mode == "frequency-fault":
        path = target / "collect-data.ts"
        content = path.read_text()
        accumulation = "cloudflareProducts[product] = (cloudflareProducts[product] || 0) + 1;"
        assert content.count(accumulation) == 1
        path.write_text(content.replace(accumulation, "cloudflareProducts[product] = 1;"))
    markup_case = {"repaired": "mixed", "frequency-fault": "normal"}.get(mode, mode)
    html = PAGES[markup_case]
    page.write_text(html)
    parser = Links()
    parser.feed(html)
    expected = sorted(parser.slugs)
    print("Independent HTMLParser fixture slugs:", expected, flush=True)
    status = cmd(["./node_modules/.bin/tsx", "collect-data.ts", "--check-apps"], target, env)
    if status:
        return status
    status = cmd(["npm", "run", "collect"], target, env)
    if status:
        return status
    status = cmd(["npm", "test"], target, env)
    if status:
        return status
    actual = [row_ids(path) for path in snapshots]
    print("Observed root and website slugs:", actual, flush=True)
    success = all(slugs == expected for slugs in actual)
    print("Named app membership:", "PASS" if success else "FAIL", flush=True)
    # Assess counts on the rows actually delivered, separately from missing source rows.
    fixture_products = {"fern": ["Workers", "D1"], "moss": ["Workers"]}
    for path in snapshots:
        data = json.loads((target / path).read_text())
        incidence = {row["slug"]: sorted(row["cloudflare"]["products"]) for row in data["apps"]}
        expected_rows = {slug: sorted(fixture_products[slug]) for slug in row_ids(path)}
        assert incidence == expected_rows, (path, incidence, expected_rows)
        counts = Counter(product for products in expected_rows.values() for product in products)
        observed = data["summary"]["cloudflareProducts"]
        match = observed == dict(counts)
        print(path, "row products", incidence, "expected counts", dict(counts), "observed", observed,
              "PASS" if match else "FAIL", flush=True)
        success = success and match
    return 0 if success else 1


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("case", choices=["frozen", *PAGES, "repaired", "frequency-fault"])
    case = args.parse_args().case
    with tempfile.TemporaryDirectory(prefix="garden-test-quality-") as scratch:
        sys.exit(trial(case, Path(scratch)))
