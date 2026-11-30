"""Run the repository commands and local controls using existing dependencies."""

import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "sources" / "lempicka"
DEPS = Path(os.environ.get(
    "LEMPICKA_DEPS", "/tmp/lempicka-current-audit-nyx4nj28/repo/node_modules"
))
SUITE = ["npm", "run", "test:worker"]
TEST = ["node", "--test", "--test-name-pattern"]
SMOKE = ["node", "smoke-worker.mjs"]
JPEG = "forwards the declared multipart JPEG type and original bytes"
PNG = "encodes a multipart upload"
URL_CASE = "sends the image to Replicate"
URL = "https://images.invalid/portrait.jpg"

# Each tuple gives source variant, optional appended test, command, env, and
# the process result expected of the frozen check. A surviving fault exits 0.
CASES = {
    "stock-suite": ("clean", False, SUITE, {}, 0),
    "png-only-suite": ("png-only", False, SUITE, {}, 0),
    "jpeg-clean": ("clean", True, TEST + [JPEG, "test/worker.test.js"], {}, 0),
    "jpeg-png-only": ("png-only", True, TEST + [JPEG, "test/worker.test.js"], {}, 1),
    "jpeg-allowed-name": ("clean", True, TEST + [JPEG, "test/worker.test.js"],
                          {"LEMPICKA_UPLOAD_NAME": "Portrait (edited).JPEG"}, 0),
    "png-byte-loss": ("lose-high-bit", False, TEST + [PNG, "test/worker.test.js"], {}, 1),
    "smoke-clean": ("clean", False, SMOKE, {}, 0),
    "smoke-renamed-output": ("renamed-output", False, SMOKE, {}, 0),
    "smoke-allowed-url": ("clean", False, SMOKE,
                         {"LEMPICKA_TEST_OUTPUT": "https://images.invalid/archive/final.jpeg?rev=2"}, 0),
    "worker-renamed-output": ("renamed-output", False,
                              TEST + [URL_CASE, "test/worker.test.js"], {}, 1),
    "smoke-upstream-error": ("clean", False, SMOKE, {"LEMPICKA_TEST_PROVIDER_STATUS": "503"}, 1),
}


def variant(source, name):
    if name == "clean":
        return source
    replacements = {
        "png-only": ('const mimeType = file.type || "image/jpeg";',
                     'const mimeType = "image/png";'),
        "lose-high-bit": ("String.fromCharCode(bytes[i]);", "String.fromCharCode(bytes[i] & 0x7f);"),
        "renamed-output": ("return new Response(JSON.stringify({ output: result.output }),",
                           "return new Response(JSON.stringify({ image: result.output }),"),
    }
    old, new = replacements[name]
    assert source.count(old) == 1
    return source.replace(old, new)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", default="all", choices=["all", *CASES])
    options = parser.parse_args()
    for package, expected in [("miniflare", "4.20260518.0"), ("workerd", "1.20260518.1")]:
        actual = json.loads((DEPS / package / "package.json").read_text())["version"]
        if actual != expected:
            raise ValueError(f"{package}: {actual} != {expected}")
        print(f"{package} {actual}", flush=True)
    print("Node", subprocess.check_output(["node", "--version"], text=True).strip(), flush=True)
    files = [
        "package.json", "src/index.js", "src/index.html", "src/prompt.js",
        "test/worker.test.js", "test/test.js", "test/test-small.jpg",
    ]
    worker = (SOURCE / "src/index.js").read_bytes().decode()
    stock_test = (SOURCE / "test/worker.test.js").read_bytes().decode()
    jpeg_case = (HERE / "multipart-case.js").read_text()
    matches = True
    with tempfile.TemporaryDirectory(prefix="lempicka-nov30-") as tmp:
        trial = Path(tmp)
        subprocess.run(["cp", "-a", "--reflink=auto", str(DEPS), str(trial / "node_modules")], check=True)
        for path in files:
            (trial / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / path, trial / path)
        shutil.copyfile(HERE / "smoke-worker.mjs", trial / "smoke-worker.mjs")
        for name, (mutation, extra_test, command, env, expected) in CASES.items():
            if options.case not in ("all", name):
                continue
            (trial / "src/index.js").write_text(variant(worker, mutation))
            (trial / "test/worker.test.js").write_text(stock_test + (jpeg_case if extra_test else ""))
            print(f"\n{name} | {mutation} | {shlex.join(command)}", flush=True)
            result = subprocess.run(command, cwd=trial, stderr=subprocess.STDOUT,
                                    stdout=subprocess.PIPE, text=True, timeout=35, env={
                                        **os.environ, "npm_config_offline": "true",
                                        "npm_config_update_notifier": "false",
                                        "npm_config_cache": str(trial / "npm-cache"),
                                        "LEMPICKA_TEST_OUTPUT": URL, **env,
                                    })
            print(result.stdout, end="")
            print(f"Observed exit {result.returncode} (expected {expected})", flush=True)
            matches = matches and result.returncode == expected
    raise SystemExit(0 if matches else 1)


if __name__ == "__main__":
    main()
