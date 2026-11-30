"""Replay /message locally with a fresh on-disk Durable Object for each case."""
import argparse
from math import comb
from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile


def term(visit):
    # Term F_(visit+2). Count compositions of n-1 made of ones and twos.
    n = visit + 2
    return str(sum(comb(n - 1 - k, k) for k in range((n - 1) // 2 + 1)))


def change(original, old, new):
    assert original.count(old) == 1
    return original.replace(old, new)


def variant(text, case):
    if case == "allowed":
        return change(text, "prevCounter + currentData.counter", "currentData.counter + prevCounter")
    if case == "history-fault":
        return change(text, "previous: currentData || null", "previous: previousData || null")
    if case == "candidate":
        text = change(text, "counter: number;", "counter: number | string;")
        text = change(text, "let counter = 2;", "let counter: number | string = 2;")
        return change(text, "counter = prevCounter + currentData.counter;",
                      "const sum = BigInt(prevCounter) + BigInt(currentData.counter);\n"
                      "counter = sum <= BigInt(Number.MAX_SAFE_INTEGER) ? Number(sum) : sum.toString();")
    return text


def phase(args, trial, source, start, end, compatibility_date):
    (trial / "src.ts").write_text(source)
    subprocess.run([args.esbuild, "src.ts", "--format=esm", "--outfile=worker.mjs", "--log-level=error"],
                   cwd=trial, check=True)
    rows = dict(start=start, terms=[term(i) for i in range(start, end + 1)], prior=term(start - 1))
    # workerd has the actual DO RPC, storage, and request/response implementations.
    # The test-only caller supplies synthetic cf metadata over a local service binding.
    config = """
using W = import "/workerd/workerd.capnp";
const config :W.Config = (services = [
  (name="worker", worker=(
    compatibilityDate="@DATE@", modules=[(name="worker.mjs", esModule=embed "worker.mjs")],
    durableObjectNamespaces=[(className="FibonacciDurableObject", uniqueKey="local-sequence", enableSql=true)],
    durableObjectStorage=(localDisk="data"),
    bindings=[(name="MY_DURABLE_OBJECT", durableObjectNamespace=(className="FibonacciDurableObject"))])),
  (name="data", disk=(path="state", writable=true)),
  (name="check", worker=(
    compatibilityDate="@DATE@", modules=[(name="visits.mjs", esModule=embed "visits.mjs")],
    bindings=[(name="APP", service="worker"), (name="ROWS", json=@ROWS@)]))
]);
"""
    (trial / "local.capnp").write_text(config.replace("@DATE@", compatibility_date)
                                      .replace("@ROWS@", json.dumps(json.dumps(rows))))
    print(f"workerd test local.capnp check for visits {start}..{end}", flush=True)
    return subprocess.run([args.workerd, "test", "local.capnp", "check"], cwd=trial).returncode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("esbuild", type=Path)
    parser.add_argument("workerd", type=Path)
    parser.add_argument("case", choices=["short", "allowed", "history-fault", "boundary", "candidate"])
    args = parser.parse_args()
    subprocess.run([args.workerd, "--version"], check=True)
    subprocess.run([args.esbuild, "--version"], check=True)
    worker = (args.source / "src/index.ts").read_text()
    config = (args.source / "wrangler.jsonc").read_text()
    compatibility_date = re.search(r'"compatibility_date":\s*"([\d-]+)"', config)[1]
    print(f"case={args.case}, configured compatibility date={compatibility_date}", flush=True)
    with tempfile.TemporaryDirectory(prefix="fibonacci-runtime-") as temporary:
        trial = Path(temporary)
        (trial / "state").mkdir()
        shutil.copyfile(Path(__file__).with_name("visits.mjs"), trial / "visits.mjs")
        if args.case in ("boundary", "candidate"):
            result = phase(args, trial, worker, 1, 76, compatibility_date)
            if result == 0:
                result = phase(args, trial, variant(worker, args.case), 77, 80, compatibility_date)
        else:
            result = phase(args, trial, variant(worker, args.case), 1, 3, compatibility_date)
        print(f"exit={result}", flush=True)
        return result


if __name__ == "__main__":
    raise SystemExit(main())
