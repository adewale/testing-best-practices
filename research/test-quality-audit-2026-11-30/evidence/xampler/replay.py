"""Run the two repository pytest cases and a local R2-to-JSONL witness."""

import asyncio
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


THIS = Path(__file__).resolve()
AUDIT = THIS.parents[3]
SOURCE = AUDIT / "sources/xampler"
PYTHON = "/usr/bin/python3.13"
TESTS = (
    "tests/test_r2_streaming.py::test_r2_byte_stream_helper",
    "tests/test_r2_pythonic.py::test_bytes_round_trip_delete_and_missing",
)


async def probe(partition):
    from tests.test_r2_streaming import FakeBucket, FakeR2Object
    from xampler.r2 import R2Bucket
    from xampler.streaming import JsonlReader

    async def stream(chunks):
        binding = FakeBucket()
        binding.obj = FakeR2Object(chunks)
        return await R2Bucket(binding).byte_stream("data.txt")

    if partition == "incomplete-eof":
        body = await stream([b"A\xc3"])
        text = "".join([part async for part in body.iter_text()])
        print(json.dumps({"text": text, "expected": "A\ufffd"}))
        assert text == "A\ufffd"
        return

    expected_records = [{"title": "café"}, {"title": "Tokyo"}]
    expected_text = '{"title":"café"}\n{"title":"Tokyo"}'
    wire = expected_text.encode("utf-8")
    boundary = wire.index("é".encode("utf-8")) + 1
    chunks = [wire] if partition == "whole" else [wire[:boundary], wire[boundary:]]
    assert b"".join(chunks) == wire
    raw = await stream(chunks)
    actual_bytes = b"".join([chunk async for chunk in raw.iter_bytes()])
    text_stream = await stream(chunks)
    text = "".join([part async for part in text_stream.iter_text()])
    line_stream = await stream(chunks)
    lines = [line async for line in line_stream.iter_lines()]
    record_stream = await stream(chunks)
    records = [row async for row in JsonlReader(record_stream.iter_lines()).records()]
    print(json.dumps({"chunk_lengths": [len(chunk) for chunk in chunks],
                      "bytes_preserved": actual_bytes == wire,
                      "text": text, "lines": lines, "records": records,
                      "expected_records": expected_records}))
    assert actual_bytes == wire
    assert records == expected_records, (records, expected_records)
    assert text == expected_text
    assert lines == expected_text.split("\n")


def checkout(destination):
    files = [*SOURCE.glob("xampler/**/*.py"), SOURCE / "pyproject.toml",
             SOURCE / "tests/conftest.py", SOURCE / "tests/test_r2_streaming.py",
             SOURCE / "tests/test_r2_pythonic.py"]
    tree = json.loads((AUDIT / "trees/xampler.json").read_text())
    hashes = {entry["path"]: entry["sha"] for entry in tree["tree"]}
    for file in files:
        raw = file.read_bytes()
        path = file.relative_to(SOURCE)
        assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == hashes[str(path)]
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file, target)


def compare():
    receipts = {}
    pytest_args = ["-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider",
                   "-p", "pytest_asyncio.plugin", "-p", "_hypothesis_pytestplugin", *TESTS]
    owner = Path("xampler/streaming.py")
    with tempfile.TemporaryDirectory(prefix="xampler-stream-") as temp:
        for variant in ("pinned", "truncated-bytes", "incremental-decoder"):
            scratch = Path(temp) / variant
            checkout(scratch)
            path = scratch / owner
            if variant == "truncated-bytes":
                original = "            yield chunk\n"
                assert path.read_text().count(original) == 1
                path.write_text(path.read_text().replace(original, "            yield chunk[:-1]\n"))
            if variant == "incremental-decoder":
                original = ('        async for chunk in self.iter_bytes():\n'
                            '            yield chunk.decode(encoding, errors="replace")')
                replacement = ('        decoder = codecs.getincrementaldecoder(encoding)(errors="replace")\n'
                               '        async for chunk in self.iter_bytes():\n'
                               '            part = decoder.decode(chunk)\n'
                               '            if part:\n'
                               '                yield part\n'
                               '        final = decoder.decode(b"", final=True)\n'
                               '        if final:\n'
                               '            yield final')
                source = path.read_text()
                assert source.count(original) == 1
                path.write_text(source.replace("import json\n", "import codecs\nimport json\n", 1)
                                .replace(original, replacement))
            # Test-runner wheels and the cached cfboundary 0.1.11 source are read-only
            # inputs. Each process has a separate scratch working copy and no .pyc writes.
            env = {**os.environ, "PYTHONPATH": os.pathsep.join(
                      [str(scratch), "/tmp/xampler-audit-wheels", "/tmp/xampler-audit-deps"]),
                   "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                   "HYPOTHESIS_STORAGE_DIRECTORY": str(scratch / ".hypothesis")}
            modes = ["pytest"] if variant == "truncated-bytes" else [
                "pytest", "whole", "split", "incomplete-eof"]
            for mode in modes:
                args = pytest_args if mode == "pytest" else [str(THIS), "probe", mode]
                result = subprocess.run([PYTHON, *args], cwd=scratch, env=env,
                                        capture_output=True, text=True, timeout=25)
                receipts[f"{variant}/{mode}"] = {"exit": result.returncode,
                                                  "stdout": result.stdout.strip(),
                                                  "stderr": result.stderr.strip()}
    print(json.dumps(receipts, indent=2))
    expected_failures = {"pinned/split", "truncated-bytes/pytest"}
    assert {key for key, row in receipts.items() if row["exit"]} == expected_failures


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "probe":
        asyncio.run(probe(sys.argv[2]))
    else:
        compare()
