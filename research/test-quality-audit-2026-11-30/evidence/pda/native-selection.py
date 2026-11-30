"""Run the repository's own Node suite on a copied candidate-selection implementation."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[3]
source = root / "sources/pda/scripts"
mode = sys.argv[1]
edits = {
    "oldest": "    .sort(compare);\n  return fits.at(0) ?? null;",
    "descending": "    .sort((a, b) => compare(b, a));\n  return fits.at(0) ?? null;",
}
with tempfile.TemporaryDirectory(prefix="pda-selection-") as directory:
    scratch = Path(directory)
    for name in ("upgrade-report.ts", "upgrade-report.test.mjs"):
        shutil.copyfile(source / name, scratch / name)
    owner = scratch / "upgrade-report.ts"
    original = "    .sort(compare);\n  return fits.at(-1) ?? null;"
    code = owner.read_text()
    assert code.count(original) == 1
    owner.write_text(code.replace(original, edits[mode]))
    result = subprocess.run(["node", "--test", "upgrade-report.test.mjs"], cwd=scratch)
    sys.exit(result.returncode)
