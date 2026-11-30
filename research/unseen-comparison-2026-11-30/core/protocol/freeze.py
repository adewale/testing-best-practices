"""Seal or verify the fixed holdout sources, protocol, and offline evaluator."""

import argparse
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "SHA256SUMS"
CACHE_NAMES = {"__pycache__", ".pytest_cache"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def core_files():
    paths = []
    for name in ("cases", "private", "protocol"):
        for path in (ROOT / name).rglob("*"):
            if any(part in CACHE_NAMES for part in path.relative_to(ROOT).parts):
                continue
            if path.is_symlink():
                raise ValueError(f"Unexpected symlink {path}")
            if path.is_file():
                paths.append(path)
    return sorted(paths, key=lambda p: p.relative_to(ROOT).as_posix())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "verify"))
    action = parser.parse_args().action
    paths = core_files()
    expected = "".join(f"{digest(path)}  {path.relative_to(ROOT).as_posix()}\n" for path in paths)
    if action == "seal":
        with MANIFEST.open("x", encoding="utf-8") as file:
            file.write(expected)
        for path in [*paths, MANIFEST]:
            path.chmod(0o444)
    if MANIFEST.read_text() != expected:
        raise SystemExit("Integrity check failed: the frozen source inventory or bytes differ.")
    print(f"{digest(MANIFEST)}  SHA256SUMS  ({len(paths)} core files)")


if __name__ == "__main__":
    main()
