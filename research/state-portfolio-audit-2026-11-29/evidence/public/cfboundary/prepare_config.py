"""Run the shipped example preparation command in a disposable project directory."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


D1_VAR = "CFBOUNDARY_LIVE_D1_DATABASE_ID"
KV_VAR = "CFBOUNDARY_LIVE_KV_NAMESPACE_ID"
D1_ID = "00000000-0000-4000-8000-000000000001"
KV_ID = "00000000000000000000000000000002"


def prepare(example, exported):
    completed = subprocess.run(
        [sys.executable, "-B", "scripts/prepare_deploy.py"],
        cwd=example,
        env=exported,
        capture_output=True,
        text=True,
    )
    if completed.stderr:
        raise RuntimeError(completed.stderr)
    config = json.loads((example / "wrangler.deploy.jsonc").read_text())
    return {
        "exit": completed.returncode,
        "database_id": config["d1_databases"][0]["database_id"],
        "kv_id": config["kv_namespaces"][0]["id"],
    }


def main():
    source = Path(sys.argv[1]).resolve()
    source_example = source / "examples" / "live_worker"
    with tempfile.TemporaryDirectory(prefix="cfboundary-prepare-") as temp:
        project = Path(temp)
        example = project / "examples" / "live_worker"
        (example / "scripts").mkdir(parents=True)
        (example / "src").mkdir()
        shutil.copytree(source / "cfboundary", project / "cfboundary")
        shutil.copy2(source_example / "wrangler.jsonc", example)
        shutil.copy2(source_example / "scripts" / "prepare_deploy.py", example / "scripts")

        observations = {
            "provided": prepare(example, {D1_VAR: D1_ID, KV_VAR: KV_ID}),
            "empty_database": prepare(example, {D1_VAR: "", KV_VAR: KV_ID}),
            "empty_kv": prepare(example, {D1_VAR: D1_ID, KV_VAR: ""}),
            "omitted_database": prepare(example, {KV_VAR: KV_ID}),
        }
    print(json.dumps(observations, indent=2))
    assert observations["provided"] == {"exit": 0, "database_id": D1_ID, "kv_id": KV_ID}
    assert observations["omitted_database"]["exit"] == 1
    return int(any(observations[name]["exit"] == 0 for name in ("empty_database", "empty_kv")))


if __name__ == "__main__":
    raise SystemExit(main())
