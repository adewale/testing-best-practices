"""Exercise pinned package scripts on a synthetic company directory, entirely offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources/who-to-bother-at-on-x"
LOCAL_MODULES = os.environ.get("DIRECTORY_AUDIT_MODULES")
DEPS = Path(LOCAL_MODULES or "/tmp/who-to-bother-test-audit-alffr0yh/node_modules")
CONFIG_DEP = (DEPS / "get-tsconfig" if LOCAL_MODULES else
              Path("/tmp/sa-gardener-audit-re5blk7i/node_modules/get-tsconfig"))
PACKAGE_VERSIONS = {
    "tsx": "4.20.6", "valibot": "1.1.0", "esbuild": "0.25.12",
    "@esbuild/linux-x64": "0.25.12", "get-tsconfig": "4.13.0", "resolve-pkg-maps": "1.0.0",
}


def copy_pinned(work, paths):
    tree = json.loads((ROOT / "trees/who-to-bother-at-on-x.json").read_text())
    if tree["sha"] != "ef84617122516fce7f09c26da9c5783bd55fe40e" or tree["truncated"]:
        raise RuntimeError("Unexpected source tree")
    blobs = {entry["path"]: entry["sha"] for entry in tree["tree"] if entry["type"] == "blob"}
    for path in paths:
        original = (SOURCE / path).read_bytes()
        if hashlib.sha1(f"blob {len(original)}\0".encode() + original).hexdigest() != blobs[path]:
            raise RuntimeError(f"Unexpected source blob for {path}")
        (work / path).parent.mkdir(parents=True, exist_ok=True)
        (work / path).write_bytes(original)


def prepare(work):
    copy_pinned(work, ("package.json", "tsconfig.json", "src/scripts/validate-companies.ts",
                       "src/scripts/generate-sitemap.ts", "src/data/companies/schema.ts",
                       "src/data/companies/schema.json"))
    modules = work / "node_modules"
    for package, version in PACKAGE_VERSIONS.items():
        src = CONFIG_DEP if package == "get-tsconfig" else DEPS / package
        if json.loads((src / "package.json").read_text())["version"] != version:
            raise RuntimeError(f"Expected {package} {version} in {src}")
        shutil.copytree(src, modules / package)
    (modules / ".bin").mkdir()
    (modules / ".bin/tsx").symlink_to("../tsx/dist/cli.mjs")
    (work / "public").mkdir()
    (work / "tmp").mkdir()


def invoke(work, name):
    command = ["npm", "--offline", "--silent", "run", name]
    env = {**os.environ, "TMPDIR": str(work / "tmp"),
           "XDG_CACHE_HOME": str(work / "cache"), "npm_config_cache": str(work / "npm-cache"),
           "npm_config_update_notifier": "false", "TSX_DISABLE_CACHE": "1"}
    result = subprocess.run(command, cwd=work, env=env, text=True,
                            capture_output=True, timeout=20)
    print(f"$ {shlex.join(command)}\n{result.stdout}{result.stderr}exit={result.returncode}")
    return result


def check(case, work):
    if case == "fork-workflows":
        import yaml
        copy_pinned(work, (".github/workflows/action-pinning.yml", ".github/workflows/validate.yml"))
        workflow = yaml.safe_load((work / ".github/workflows/action-pinning.yml").read_bytes())
        step = next(s for s in workflow["jobs"]["action-pinning"]["steps"]
                    if s["name"] == "Reject mutable action and reusable workflow references")
        checker = Path(os.environ.get("DIRECTORY_AUDIT_ZIZMOR",
            "/tmp/who-to-bother-test-audit-alffr0yh/pin-tool/package/bin/zizmor"))
        version = subprocess.check_output([checker, "--version"], text=True).strip()
        if version != "zizmor 1.32.0":
            raise RuntimeError(f"Unexpected local scanner version: {version}")
        env = {**os.environ, "PATH": str(checker.parent) + os.pathsep + os.environ["PATH"],
               "RUNNER_TEMP": str(work), "XDG_CACHE_HOME": str(work / "cache")}
        result = subprocess.run(["bash", "-eo", "pipefail", "-c", step["run"]],
                                cwd=work, env=env, capture_output=True, text=True, timeout=30)
        print(f"{version}, exact workflow step: {step['name']}\n{result.stdout}{result.stderr}")
        print(f"workflow shell exit={result.returncode}")
        findings = json.loads((work / "action-pinning.json").read_text())
        print("Findings selected by the workflow:", sum(f["ident"] == "unpinned-uses" for f in findings))
        return result.returncode
    prepare(work)
    subject_ids = ["paper-lab", "widget-lab"]
    if case in ("slug-words", "scratch-repair"):
        subject_ids = ["schema-lab", "template-lab"]
    ids = ["fixture-control", *subject_ids]
    for slug in ids:
        company = {"id": slug, "name": "Offline fixture", "description": "Synthetic data",
                   "logoType": "fixture", "categories": [
                       {"name": "Sample", "contacts": [{"product": "Sample",
                        "handles": ["@offline_fixture_not_an_account"]}]}]}
        if case == "missing-description" and slug == "widget-lab":
            del company["description"]
        text = (json.dumps(company, sort_keys=True, indent=4) if case == "reformatted"
                else json.dumps(company))
        (work / f"src/data/companies/{slug}.json").write_text(text + "\n")

    if case == "scratch-repair":
        generator = work / "src/scripts/generate-sitemap.ts"
        before = 'file.endsWith(".json") &&\n        !file.includes("template") &&\n        !file.includes("schema")'
        source = generator.read_text()
        if source.count(before) != 1:
            raise RuntimeError("Unexpected pinned filter")
        generator.write_text(source.replace(before, 'file.endsWith(".json") && file !== "schema.json"'))

    validation = invoke(work, "validate")
    if case == "missing-description":
        if validation.returncode != 1 or "description:" not in validation.stdout:
            raise RuntimeError("Required-field control did not reach the description guard")
        return validation.returncode
    if validation.returncode:
        return validation.returncode

    sitemap = invoke(work, "generate-sitemap")
    if sitemap.returncode:
        return sitemap.returncode
    root = ElementTree.parse(work / "public/sitemap.xml")
    paths = [urlsplit(node.text).path for node in root.findall(".//{*}loc")]
    expected = sorted("/" + slug for slug in ids)
    observed = sorted(path for path in paths if path in expected)
    print("Expected one route per synthetic input file:", expected)
    print("Observed XML paths:", sorted(paths))
    return int(observed != expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("fork-workflows", "plain", "missing-description", "reformatted",
                                         "slug-words", "scratch-repair"))
    case = parser.parse_args().case
    with tempfile.TemporaryDirectory(prefix="who-to-bother-schema-audit-") as temp:
        sys.exit(check(case, Path(temp)))
