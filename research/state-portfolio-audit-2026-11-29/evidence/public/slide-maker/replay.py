"""Run two exact Slide Maker CLIs in disposable fixtures with a local Slidev stand-in."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[3]
BLOBS = {
    "tools/build.py": "84bdd89b6c4fe18723c1403fd5a70ce9dac56144",
    "tools/build-and-verify.py": "f335eb1fa54cc96f87e84da5c600bcd41ee58d35",
    "generated-decks/planet-cf/slides.md": "ca6e4d322b4e0ce5f0db9ac8c0ffb0072e9f3963",
}
SHIM = """import pathlib
import sys

args = sys.argv[1:]
assert len(args) == 6 and args[:3] == ["slidev", "build", "--base"] and args[4] == "--out", args
out = pathlib.Path(args[5])
(out / "assets").mkdir(parents=True, exist_ok=True)
(out / "index.html").write_text("<html><head></head><body></body></html>")
(out / "assets" / "style.css").write_text(".slidev-layout,.slidev-vclick-target,.slidev-vclick-hidden{color:var(--deck-fg)}")
"""


def prepare_deck(path, title):
    (path / "styles").mkdir(parents=True)
    (path / "slides.md").write_text(f"---\ntitle: {title}\n---\n\n# {title}\n")
    (path / "styles/tokens.css").write_text(":root { --deck-fg: black }\n")
    (path / "styles/index.css").write_text("@import './tokens.css';\n")


def verify(repo, env, *deck_args):
    proc = subprocess.run(
        [sys.executable, str(repo / "tools/build-and-verify.py"), *deck_args],
        cwd=repo, env=env, capture_output=True, text=True, check=False,
    )
    checked = re.findall(r"^\[([^\]]+)\]$", proc.stdout, re.MULTILINE)
    result = [line for line in proc.stdout.splitlines() if line.startswith("RESULT:")]
    if len(result) != 1:
        raise RuntimeError(proc.stderr or proc.stdout)
    return {"exit": proc.returncode, "checked": checked, "result": result[0]}


def run_case(source, case):
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        repo = work / "repo"
        (repo / "tools").mkdir(parents=True)
        for filename in ["tools/build.py", "tools/build-and-verify.py"]:
            shutil.copy2(source / filename, repo / filename)
        (repo / "node_modules").mkdir()  # Skip npm install in the real build script.
        shim_dir = work / "shim"
        shim_dir.mkdir()
        npx = shim_dir / "npx"
        npx.write_text(f"#!{sys.executable}\n{SHIM}")
        npx.chmod(0o700)
        env = {
            "PATH": str(shim_dir),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        prepare_deck(repo / "examples/demo", "Demo")
        prepare_deck(repo / "examples/reference", "Reference")
        (repo / "examples/view.html").write_text("<html></html>")
        bundled = repo / "generated-decks/planet-cf"
        prepare_deck(bundled, "Planet CF")
        shutil.copy2(source / "generated-decks/planet-cf/slides.md", bundled / "slides.md")
        slug = "planet-cf" if case == "collision" else "field-notes"
        personal_root = work / "elsewhere" if case == "external" else repo / "decks"
        personal = personal_root / slug
        prepare_deck(personal, "Field briefing")
        if case == "external":
            env["DECKS_DIR"] = str(personal_root)
        build = subprocess.run(
            [sys.executable, str(repo / "tools/build.py")],
            cwd=repo, env=env, capture_output=True, text=True, check=True,
        )
        site = repo / "examples/_build"
        published = (site / slug / "slides.md").read_bytes()
        result = {
            "build_exit": build.returncode,
            "published_matches_personal": published == (personal / "slides.md").read_bytes(),
            "published_matches_bundled": published == (bundled / "slides.md").read_bytes(),
            "catalog_entries": [
                line for line in (site / "llms.txt").read_text().splitlines()
                if f"](/{slug}/slides.md)" in line
            ],
            "initial": verify(repo, env),
        }

        if case == "collision":
            # The verifier treats a missing source styles/index.css as critical.
            (personal / "styles/index.css").unlink()
            result["stimulus"] = "removed personal source styles/index.css"
        else:
            (site / slug / "index.html").unlink()
            result["stimulus"] = "removed built personal index.html"
        result["automatic_after_removal"] = verify(repo, env)
        result["explicit_after_removal"] = verify(repo, env, f"{personal}:{slug}")
        assert result["explicit_after_removal"]["exit"] == 1
        assert result["initial"]["exit"] == 0
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=ROOT / "sources/slide-maker")
    source = parser.parse_args().source.resolve()
    for filename, expected in BLOBS.items():
        raw = (source / filename).read_bytes()
        actual = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if actual != expected:
            raise ValueError(f"unexpected Git blob at {filename}")
    cases = {name: run_case(source, name) for name in ["distinct_default", "collision", "external"]}
    control, collision, external = cases.values()
    assert control["published_matches_personal"] and control["automatic_after_removal"]["exit"] == 1
    assert not collision["published_matches_personal"] and collision["published_matches_bundled"]
    assert len(collision["catalog_entries"]) == 2
    assert collision["initial"]["checked"].count("planet-cf") == 2
    assert collision["automatic_after_removal"]["exit"] == 0
    assert external["published_matches_personal"] and "field-notes" not in external["initial"]["checked"]
    assert external["automatic_after_removal"]["exit"] == 0
    print(json.dumps(cases, indent=2))


if __name__ == "__main__":
    main()
