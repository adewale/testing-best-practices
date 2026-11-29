"""Run the pinned Skill Creator CLI against a disposable local skill."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def package(cli, cwd, *args):
    return subprocess.run(
        [sys.executable, "-B", str(cli), *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=10,
    )


def members(path):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        return sorted(archive.namelist())


def main():
    cli = Path(sys.argv[1]).resolve() / "skill-creator/scripts/package_skill.py"
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        skill = root / "demo"
        skill.mkdir()
        manifest = skill / "SKILL.md"
        manifest.write_text("---\nname: demo\ndescription: A sample skill.\n---\n")
        asset = skill / "notes.txt"
        asset.write_text("An ordinary bundled resource.\n")
        expected = ["demo/SKILL.md", "demo/notes.txt"]

        # Control: publish to a sibling directory, then inspect its actual bytes.
        dist = root / "dist"
        archive = dist / "demo.zip"
        first = package(cli, root, skill, dist)
        assert first.returncode == 0, first.stdout + first.stderr
        assert members(archive) == expected
        before = archive.read_bytes()
        print(f"Sibling output, first build: exit {first.returncode}, members {expected}")

        # A pre-1980 input modification time triggers a real ZIP write failure.
        os.utime(asset, (0, 0))
        failed = package(cli, root, skill, dist)
        assert failed.returncode == 1, failed.stdout + failed.stderr
        error = next(line for line in failed.stdout.splitlines() if "Error creating zip file" in line)
        assert "1980" in error, error
        remaining = members(archive)
        same_bytes = archive.read_bytes() == before
        assert not same_bytes and "demo/notes.txt" not in remaining
        print(f"Sibling output, failed rebuild: exit {failed.returncode}, {error}")
        print(f"Previous ZIP preserved: {same_bytes}. Published members after failure: {remaining}")

        # A second control: the same asset with a ZIP-representable time.
        os.utime(asset, (946684800, 946684800))
        recovered = package(cli, root, skill, dist)
        assert recovered.returncode == 0, recovered.stdout + recovered.stderr
        assert members(archive) == expected
        print(f"Sibling output, retry: exit {recovered.returncode}, members {expected}")

        # Documented default output directory is the invoking process's cwd.
        local = skill / "demo.zip"
        assert not local.exists()
        in_place = package(cli, skill, ".")
        assert in_place.returncode == 0, in_place.stdout + in_place.stderr
        actual = members(local)
        assert actual == sorted(expected + ["demo/demo.zip"])
        print(f"Default output from inside skill: exit {in_place.returncode}, members {actual}")


if __name__ == "__main__":
    main()
