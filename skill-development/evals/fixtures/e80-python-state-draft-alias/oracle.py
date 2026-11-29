"""Grade the regression against an owned snapshot, a per-SKU index and a shared row."""

import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent
sys.path.insert(0, str(FIXTURE.parents[1]))
from behavioral_oracle import grade


def implementation(version):
    module = "packing_slip.py"
    return {module: (FIXTURE / version / module).read_text()}


if __name__ == "__main__":
    raise SystemExit(grade(
        FIXTURE,
        implementation("fixed"),
        {"captured slip shares a draft row": implementation("buggy")},
        equivalents={"per-SKU index": implementation("equivalent")},
    ))
