"""Compare declared submission snapshots with all authored fixture sample files."""
import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skill-development/scripts"))
from prompt_eval_registry import IGNORED_DIRECTORIES

spec = importlib.util.spec_from_file_location("runner", ROOT / "skill-development/scripts/run-prompt-evals.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def main():
    rows = []
    for ev, fixture in runner.load_evals():
        if fixture is None:
            continue
        manifest = json.loads((fixture / "manifest.json").read_text())
        samples = []
        for kind in ("good", "bad"):
            samples += manifest.get(kind + "_samples", [manifest[kind + "_sample"]] if kind + "_sample" in manifest else [])
        for name in samples:
            source = fixture / name
            with tempfile.TemporaryDirectory() as tmp:
                destination = Path(tmp) / "submission"
                try:
                    runner.stage_submission(source, destination, ev)
                except ValueError as error:
                    assert ev["id"].startswith("E75-") and name == "samples/prose-only", (ev["id"], name, str(error))
                    rows.append({"eval": ev["id"], "sample": name, "status": "unavailable", "reason": str(error)})
                    continue
                actual = sorted(str(p.relative_to(destination)) for p in destination.rglob("*") if p.is_file())
                expected, ignored = [], []
                for path in source.rglob("*"):
                    if path.is_file():
                        relative = path.relative_to(source)
                        (ignored if set(relative.parts[:-1]) & IGNORED_DIRECTORIES else expected).append(str(relative))
                assert actual == sorted(expected), (ev["id"], name, actual, expected)
                hashes = {}
                for relative in actual:
                    original = (source / relative).read_bytes()
                    assert (destination / relative).read_bytes() == original, (ev["id"], name, relative)
                    hashes[relative] = hashlib.sha256(original).hexdigest()
                rows.append({"eval": ev["id"], "sample": name, "status": "complete", "files": actual,
                             "sha256": hashes, "ignored_runtime_files": sorted(ignored)})
    print(json.dumps({"rows": rows, "complete": sum(row["status"] == "complete" for row in rows),
                      "unavailable": sum(row["status"] == "unavailable" for row in rows)}, indent=2))


if __name__ == "__main__":
    main()
