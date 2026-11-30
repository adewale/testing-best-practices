"""Replay the inherited PDF geometry tests and their public diagnostic command offline."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SCRIPT = "check_bounding_boxes.py"
TEST = "check_bounding_boxes_test.py"
VARIANTS = {
    "baseline": None,
    "below-fault": ("r1[3] <= r2[1]", "r1[3] < r2[1]"),
    "beside-fault": ("r1[2] <= r2[0]", "r1[2] < r2[0]"),
    "equivalent": ("r1[3] <= r2[1]", "r2[1] >= r1[3]"),
}


def run(directory, *args):
    print("$ python3 -B", *args)
    process = subprocess.run([sys.executable, "-B", *args], cwd=directory,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, timeout=15)
    print(process.stdout.rstrip())
    print(f"exit {process.returncode}")
    return process


def replay(source, variant):
    print(f"\n{variant} | Python {sys.version.split()[0]} | {VARIANTS[variant]}")
    with tempfile.TemporaryDirectory() as scratch:
        directory = Path(scratch)
        for name in (SCRIPT, TEST):
            shutil.copyfile(source / name, directory / name)
        if VARIANTS[variant]:
            path = directory / SCRIPT
            before, after = VARIANTS[variant]
            original = path.read_text()
            assert original.count(before) == 1, "unexpected source preimage"
            path.write_text(original.replace(before, after))

        suite = run(directory, TEST, "-v")
        assert "Ran 10 tests" in suite.stdout
        if variant == "beside-fault":
            assert suite.returncode == 1 and "FAILED (failures=1)" in suite.stdout
            assert "FAIL: test_edge_touching_boxes" in suite.stdout
        else:
            assert suite.returncode == 0

        field = {"description": "Family name", "field_label": "Family name", "page_number": 1,
                 "label_bounding_box": [10, 10, 60, 30], "entry_text": {"text": "Bell"}}
        fields = {"pages": [{"page_number": 1, "image_width": 200, "image_height": 150}],
                  "form_fields": [field]}
        for layout, entry in (("below-touch", [10, 30, 60, 50]),
                              ("below-overlap", [10, 29, 60, 49])):
            field["entry_bounding_box"] = entry
            fixture = directory / f"{layout}.json"
            fixture.write_text(json.dumps(fields))
            cli = run(directory, SCRIPT, fixture.name)
            assert cli.returncode == 0
            expected_success = layout == "below-touch" and variant != "below-fault"
            assert ("SUCCESS:" in cli.stdout) == expected_success
            assert ("FAILURE: intersection" in cli.stdout) != expected_success


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=(*VARIANTS, "all"))
    parser.add_argument("--source", type=Path, help="Path to the frozen repository root")
    args = parser.parse_args()
    repo = args.source or Path(__file__).resolve().parents[3] / "sources" / "awesome-claude-skills"
    for name in (VARIANTS if args.variant == "all" else (args.variant,)):
        replay(repo / "document-skills" / "pdf" / "scripts", name)
