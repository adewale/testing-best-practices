"""Replay two ordinary fixture contracts. Run with the existing pytest/PyYAML venv."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import yaml

HERE = Path(__file__).resolve().parent
SOURCES = HERE.parents[2] / "sources/testing-best-practices"
GIT_REPO = Path("/workspace/testing-best-practices")
BASE = "bd48fe3edf05e2c8371aa517557fe530c1a1cf65"
PR = "683cc411c3d1cb26b45f1b02fa6e8a30f84a2ff6"
DEV = Path("skill-development")
RUNNER = DEV / "scripts/run-prompt-evals.py"
NATIVE = DEV / "scripts/test-run-prompt-evals.py"
CASE = {24: "e24-python-recorded-api-fixture", 47: "e47-python-digest-roundtrip"}
BASE_ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}

KVSTORE = '''import json
import os
import zlib

class KvStore:
    def __init__(self):
        self.records = {}

    def set(self, key, value, ttl=None):
        self.records[key] = (value, ttl)

    def items(self):
        return [(key, value, ttl) for key, (value, ttl) in self.records.items()]

def save(store, path, format):
    rows = [(key, sorted(value) if isinstance(value, set) else value,
             isinstance(value, set), ttl) for key, value, ttl in store.items()]
    raw = json.dumps(rows).encode()
    path.write_bytes(zlib.compress(raw) if format == "binary" else raw)

def load(path, format):
    raw = path.read_bytes()
    rows = json.loads(zlib.decompress(raw) if format == "binary" else raw)
    store = KvStore()
    for key, value, is_set, ttl in rows:
        store.set(key, set(value) if is_set else value,
                  ttl=None if os.environ["AUDIT_DROP_TTLS"] == "1" else ttl)
    return store
'''
API = '''from types import SimpleNamespace

def parse_user_response(recording):
    return SimpleNamespace(**recording["data"])
'''


def put(target, value):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(value)


def blob(revision, rel):
    if revision == BASE:
        return (SOURCES / rel).read_bytes()
    return subprocess.check_output(["git", "-C", str(GIT_REPO), "show", f"{revision}:{rel}"])


def capture(command, cwd, env, expected):
    p = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=30)
    if p.returncode != expected:
        raise RuntimeError(f"{command} in {cwd}: expected {expected}, got {p.returncode}\n{p.stdout}\n{p.stderr}")
    return p


def result(p):
    return {"exit": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}


def fixture(case):
    return DEV / "evals/fixtures" / CASE[case]


def trial_copy(target, rev, case):
    files = [RUNNER, DEV / "evals/evals.json"]
    if rev == PR:
        files.extend([DEV / "scripts/prompt_eval_registry.py", DEV / "scripts/prompt_eval_outcomes.py"])
    files.extend(fixture(case) / name for name in ("manifest.json", "oracle.py", "prompt.md"))
    for rel in files:
        put(target / rel, blob(rev, rel))


def score(temp, rev, case, label, candidate, oracle_expected):
    trial = temp / f"route-{rev[:8]}-{case}-{label}"
    trial_copy(trial, rev, case)
    cmd = [sys.executable, str(RUNNER), "--eval", CASE[case].replace("e","E",1),
           "--candidate-dir", str(candidate)]
    p = capture(cmd, trial, BASE_ENV, 0 if oracle_expected else 1)
    receipt, = (trial / DEV / "eval-runs").glob("*/*/result.json")
    grade = json.loads(receipt.read_text())
    assert grade["oracle_pass"] is oracle_expected, grade
    return {"case": case, "candidate": label, "revision": rev, "exit": p.returncode,
            "oracle_pass": grade["oracle_pass"], "oracle_detail": grade["oracle_detail"],
            "score": grade["score"]}


def update(path, first, second):
    old = path.read_text()
    assert old.count(first) == 1, (path, first)
    path.write_text(old.replace(first, second))


def main():
    out = {"routes": [], "candidate_pytest": [], "runner_native": None}
    with tempfile.TemporaryDirectory(prefix="tbp-case-calibration-") as name:
        temp = Path(name)
        shim = temp / "audit-reference"
        put(shim / "kvstore.py", KVSTORE.encode())
        put(shim / "app/api_client.py", API.encode())
        for path in (NATIVE, RUNNER, DEV / "evals/rubric.md"):
            put(temp / "native" / path, blob(BASE, path))
        p = capture([sys.executable, str(NATIVE)], temp / "native", BASE_ENV, 0)
        out["runner_native"] = result(p)
        for case in (47, 24):
            origin = SOURCES / fixture(case) / "samples"
            candidates = {}
            labels = ["good", "bad", "before-object", "reversed-equality"] if case == 47 else ["good", "bad", "yaml"]
            for label in labels:
                candidate = temp / "candidate" / str(case) / label
                shutil.copytree(origin / ("bad" if label == "bad" else "good"), candidate)
                candidates[label] = candidate
                if label in ("before-object", "reversed-equality"):
                    other = "canonical(store) == before" if label == "before-object" else "before == canonical(reloaded)"
                    update(candidate / "tests/test_persistence.py", "canonical(reloaded) == before", other)
                if label == "yaml":
                    recorded = candidate / "tests/fixtures/api/user.ok.json"
                    payload = json.loads(recorded.read_text())
                    recorded.with_suffix(".yaml").write_text(yaml.safe_dump(payload, sort_keys=False))
                    assert yaml.safe_load(recorded.with_suffix(".yaml").read_text()) == payload
                    recorded.unlink()
                    test = candidate / "tests/test_api_client.py"
                    update(test, "import json", "import yaml")
                    update(test, "json.loads(", "yaml.safe_load(")
                    update(test, "user.ok.json", "user.ok.yaml")
                for rev in (BASE, PR):
                    out["routes"].append(score(temp, rev, case, label, candidate, label not in ("bad", "yaml")))

            for label, candidate in candidates.items():
                if label == "bad":
                    continue
                for fault in (False, True):
                    trial = temp / "pytest" / str(case) / label / ("fault" if fault else "healthy")
                    shutil.copytree(candidate, trial)
                    env = {**BASE_ENV, "PYTHONPATH": str(shim), "AUDIT_DROP_TTLS": str(int(case == 47 and fault))}
                    if case == 24 and fault:
                        record, = (trial / "tests/fixtures/api").glob("user.ok.*")
                        is_yaml = record.suffix == ".yaml"
                        payload = (yaml.safe_load if is_yaml else json.loads)(record.read_text())
                        payload["status"] = payload.pop("statusCode")
                        record.write_text((yaml.safe_dump if is_yaml else json.dumps)(payload))
                    should_fail = fault and label != "before-object"
                    test_file = "tests/test_persistence.py" if case == 47 else "tests/test_api_client.py"
                    p = capture([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short", test_file],
                                trial, env, 1 if should_fail else 0)
                    observed = result(p)
                    observed["stdout"] = observed["stdout"].replace(str(temp), "<scratch>")
                    out["candidate_pytest"].append({"case": case, "candidate": label, "fault": fault, **observed})
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
