"""Compare Rayner's selected native assertion and the documented byte limits in clean copies."""
from pathlib import Path
import argparse
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "sources" / "rayner"
FILES = [
    "package.json", "test/page-budget.test.ts", "tools/lib/page-budget.ts",
    "app/embed-snapshots.ts", "app/embed-snapshot-codec.ts",
]
VARIANTS = {
    "baseline": None,
    "decimal-kilobytes": ("* 1024", "* 1000", 2),
    "dropped-compressed-check": (" || gzipBytes > PAGE_BUDGET.gzipBytes", "", 1),
    "equivalent-UTF8-measurement": (
        "Buffer.byteLength(html)", "new TextEncoder().encode(html).byteLength", 1
    ),
}
EXPECTED = {
    "baseline": ((0, 1), (0, 4)),
    "decimal-kilobytes": ((0, 1), (1, 2)),
    "dropped-compressed-check": ((1, 0), (1, 3)),
    "equivalent-UTF8-measurement": ((0, 1), (0, 4)),
}


def run(root, argv, expected):
    completed = subprocess.run(argv, cwd=root, capture_output=True, text=True, check=False)
    print("$", *argv)
    print(completed.stdout, end="")
    print(completed.stderr, end="")
    print("EXIT", completed.returncode)
    status, passes = expected
    assert completed.returncode == status, (argv, completed.returncode, status)
    assert f"ℹ pass {passes}\n" in completed.stdout, (argv, "unexpected test count")


print("Node", subprocess.check_output(["node", "--version"], text=True).strip())
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("variant", choices=tuple(VARIANTS), nargs="?")
selected = parser.parse_args().variant
for name in ([selected] if selected else VARIANTS):
    edit = VARIANTS[name]
    with tempfile.TemporaryDirectory(prefix="rayner-page-audit-") as scratch:
        root = Path(scratch)
        for file in FILES:
            (root / file).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / file, root / file)
        shutil.copyfile(HERE / "documented-limits.test.mjs", root / "documented-limits.test.mjs")
        if edit:
            before, after, expected_replacements = edit
            owner = root / "tools/lib/page-budget.ts"
            code = owner.read_text()
            assert code.count(before) == expected_replacements
            owner.write_text(code.replace(before, after))
        print("\nTRIAL", name)
        owner_expect, witness_expect = EXPECTED[name]
        run(root, ["node", "--test", "--test-reporter=spec", "--test-name-pattern=page budgets count",
                   "test/page-budget.test.ts"], owner_expect)
        run(root, ["node", "--test", "--test-reporter=spec", "documented-limits.test.mjs"], witness_expect)
