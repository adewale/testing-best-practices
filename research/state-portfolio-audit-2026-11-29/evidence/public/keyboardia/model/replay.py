"""Replay the six bounded model and observed-trace controls with a pinned Everystate checkout."""

import argparse
import json
from pathlib import Path
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("everystate_root", type=Path)
    args = p.parse_args()
    engine = args.everystate_root.resolve() / "wasm" / "cli.mjs"
    model = "SessionQueue.tla"
    cases = [
        ("current-invariant", [model], 12),
        ("owner-scoped-invariant", ["-config", "ScopedQueue.cfg", model], 0),
    ]
    for cfg, name in [("ObservedBehavior.cfg", "current"), ("ScopedQueue.cfg", "owner-scoped")]:
        for observed in ("A", "B"):
            expected = 20 if name == "owner-scoped" and observed == "B" else 0
            cases.append((f"{name}-trace-{observed}", ["conform", "-config", cfg, "-trace", f"observed-{observed}.jsonl", model], expected))
    directory = Path(__file__).resolve().parent
    results = []
    for name, arguments, expected in cases:
        run = subprocess.run(["node", str(engine), *arguments], cwd=directory, capture_output=True, text=True)
        if run.stderr:
            raise RuntimeError(f"{name}: {run.stderr}")
        result = json.loads(run.stdout)
        results.append({"check": name, "exit": run.returncode, "engine": result})
        if run.returncode != expected:
            raise RuntimeError(f"{name}: expected {expected}, observed {run.returncode}: {result!r}")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
