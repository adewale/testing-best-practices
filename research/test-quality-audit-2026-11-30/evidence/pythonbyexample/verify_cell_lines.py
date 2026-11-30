"""Replay the host verifier against frozen examples and isolated editorial changes."""

import ast
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources" / "pythonbyexample"
PYTHON = "/usr/bin/python3.13"
FILES = (
    "scripts/_common.py",
    "scripts/embed_example_sources.py",
    "scripts/verify_examples.py",
    "src/example_loader.py",
    "src/example_sources_data.py",
    "tests/test_parser_properties.py",
)
TREE = json.loads((ROOT / "trees" / "pythonbyexample.json").read_text())
BLOBS = {item["path"]: item["sha"] for item in TREE["tree"] if item["type"] == "blob"}
assert TREE["sha"] == "c4dd36369273a76a93bf09e8afe2034ae8df3f3d"


def verify_blob(name, data):
    digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    assert digest == BLOBS[name], name


def prepare(work):
    for name in FILES:
        data = (SOURCE / name).read_bytes()
        verify_blob(name, data)
        (work / name).parent.mkdir(exist_ok=True)
        (work / name).write_bytes(data)
    lesson_dir = work / "src/example_sources"
    lesson_dir.mkdir()
    # The embedding is a Python literal. Check every unpacked file against
    # its independent source blob in the frozen complete Git tree.
    module = ast.parse((work / "src/example_sources_data.py").read_text())
    embedded = ast.literal_eval(module.body[0].value)
    assert {f"src/example_sources/{name}" for name in embedded} == {
        name for name in BLOBS if name.startswith("src/example_sources/")
    }
    for name, source in embedded.items():
        data = source.encode()
        verify_blob(f"src/example_sources/{name}", data)
        (lesson_dir / name).write_bytes(data)
    print(f"Restored {len(embedded)} catalog files; each matched its Git blob.")


def run(work, label, args, want_exit):
    env = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        "HYPOTHESIS_STORAGE_DIRECTORY": str(work / ".hypothesis"),
        "TMPDIR": str(work / "tmp"),
    }
    result = subprocess.run(
        [PYTHON, *args], cwd=work, env=env, text=True, capture_output=True, timeout=30
    )
    display_args = "-c inspect_offsets" if args[0] == "-c" else " ".join(args)
    print(f"{label}: {PYTHON} {display_args} | exit {result.returncode}")
    for value in (result.stdout, result.stderr):
        if value.strip():
            print(value.strip().replace(str(work), "<scratch>"))
    assert result.returncode == want_exit
    return result


def set_lesson(work, page, content):
    page.write_text(content)
    run(work, "refresh embedded read path", ["scripts/embed_example_sources.py"], 0)


def check_location(work, page, label, args, line_matches_source):
    # Independent expected line: find the literal block opener in the source file.
    lines = page.read_text().splitlines()
    expected = lines.index(":::cell") + 1
    result = run(work, label, args, 1)
    match = re.search(
        r"hello-world\.md:(\d+): cell 1 output mismatch: "
        r"expected 'hello planet', got 'hello world'", result.stderr
    )
    assert match is not None
    reported = int(match.group(1))
    print(f"Opening :::cell is line {expected}; verifier reported {reported} ({lines[reported-1]!r}).")
    assert (expected == reported) == line_matches_source


def main():
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        (work / "tmp").mkdir()
        prepare(work)
        page = work / "src/example_sources/hello-world.md"
        original = page.read_text()
        verify = ["scripts/verify_examples.py", "hello-world"]
        properties = ["-m", "unittest", "discover", "-s", "tests", "-p", "test_parser_properties.py", "-v"]
        # Compare the clean loader's reported position for each parsed block
        # to the independently located literal opener in the checked-in Markdown.
        inspect_offsets = """
from collections import Counter
from pathlib import Path
from src.example_loader import load_examples
counts = Counter(lessons=0, cells=0, mismatches=0)
catalog, examples = load_examples()
for example in examples:
    slug = example["slug"]
    lines = Path(f"src/example_sources/{slug}.md").read_text().splitlines()
    openings = [(i, value[3:]) for i, value in enumerate(lines, 1)
                if value in (":::cell", ":::unsupported")]
    assert len(openings) == len(example["cells"]), slug
    counts["lessons"] += 1
    for index, ((line, kind), cell) in enumerate(zip(openings, example["cells"])):
        assert cell["kind"] == kind, (slug, index)
        counts["cells"] += 1
        if line != cell["line"]:
            counts["mismatches"] += 1
        if slug in ("hello-world", "files-and-pathlib", "packages") and index == 0:
            print(f"{slug} first {kind}: physical line {line}; loader line {cell['line']}")
print(dict(counts))
"""
        run(work, "clean catalog location census", ["-c", inspect_offsets], 0)
        run(work, "pinned frontmatter property", properties, 0)
        run(work, "pinned example", verify, 0)

        bad_output = original.replace("```output\nhello world\n", "```output\nhello planet\n")
        assert bad_output != original
        set_lesson(work, page, bad_output)
        check_location(work, page, "incorrect cell output", verify, False)
        run(work, "frontmatter property with unchanged defective location handling", properties, 0)

        expanded = original.replace(
            ":::program\n```python\n",
            ":::program\n```python\n# A comment does not change stdout.\n\n",
        ).replace('print("hello world")', "print('hello world')")
        set_lesson(work, page, expanded)
        run(work, "same program with a comment, blank line and single quotes", verify, 0)
        expanded_bad = expanded.replace("```output\nhello world\n", "```output\nhello planet\n")
        set_lesson(work, page, expanded_bad)
        check_location(work, page, "incorrect output after longer program", verify, False)

        loader = work / "src/example_loader.py"
        source = loader.read_text()
        old = "without_program = body[: match.start()] + body[match.end() :]"
        new = 'without_program = body[: match.start()] + "\\n" * match.group().count("\\n") + body[match.end() :]'
        assert source.count(old) == 1
        loader.write_text(source.replace(old, new))
        check_location(work, page, "scratch repair on longer program", verify, True)
        set_lesson(work, page, bad_output)
        check_location(work, page, "scratch repair on shipped layout", verify, True)
        set_lesson(work, page, original)
        run(work, "corrected source with original output", verify, 0)
        run(work, "frontmatter property with scratch repair", properties, 0)
        run(work, "scratch repair catalog location census", ["-c", inspect_offsets], 0)


if __name__ == "__main__":
    main()
