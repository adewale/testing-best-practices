"""Run the README's ZIP recipe and path diagnostics against disposable copies."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources" / "cf-advisor-skill"
TREE = ROOT / "trees" / "cf-advisor-skill.json"
ENTRY = Path(".claude/skills/cloudflare-advisor/SKILL.md")


def check_archive(scratch):
    snapshot = json.loads(TREE.read_text())
    assert snapshot["sha"] == "c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f"
    assert snapshot["truncated"] is False
    expected = {
        entry["path"]: entry["sha"]
        for entry in snapshot["tree"]
        if entry["type"] == "blob"
        and (entry["path"] == "SKILL.md" or entry["path"].startswith("references/"))
    }
    work = scratch / "repo"
    shutil.copytree(SOURCE, work)
    subprocess.run(["zip", "-r", "cloudflare-skill.zip", "SKILL.md", "references/"],
                   cwd=work, check=True)
    print("zip exit 0")
    with ZipFile(work / "cloudflare-skill.zip") as archive:
        files = [info.filename for info in archive.infolist() if not info.is_dir()]
        assert sorted(files) == sorted(expected), (files, expected.keys())
        for path in files:
            data = archive.read(path)
            blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
            assert blob == expected[path], path
    print(f"{len(files)} file members match their frozen paths and Git blob IDs")


def check_layout(scratch, layout):
    selected = {
        "both": {"personal", "project"},
        "personal-only": {"personal"},
        "project-only": {"project"},
        "missing-entry": {"personal"},
    }[layout]
    observed = []
    for scope in ("personal", "project"):
        location = scratch / scope
        location.mkdir()
        if scope in selected:
            shutil.copytree(SOURCE, (location / ENTRY).parent)
            if layout == "missing-entry":
                (location / ENTRY).unlink()
        result = subprocess.run(["ls", str(ENTRY)], cwd=location,
                                capture_output=True, text=True)
        observed.append(result.returncode)
        print(f"{scope} ls exit {result.returncode}: {(result.stdout or result.stderr).strip()}")
    print(f"{layout}: both paths present = {observed == [0, 0]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["archive", "both", "personal-only", "project-only", "missing-entry"])
    case = parser.parse_args().case
    with tempfile.TemporaryDirectory(prefix="cf-advisor-delivery-") as folder:
        if case == "archive":
            check_archive(Path(folder))
        else:
            check_layout(Path(folder), case)
