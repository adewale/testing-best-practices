"""Grade refresh ownership with a generation, an opaque token and a page-key guard."""

import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent
sys.path.insert(0, str(FIXTURE.parents[1]))
from behavioral_oracle import grade


def implementation(version):
    module = "preview.py"
    return {module: (FIXTURE / version / module).read_text()}


if __name__ == "__main__":
    raise SystemExit(grade(
        FIXTURE,
        implementation("fixed"),
        {"earlier refresh overwrites the same page": implementation("buggy")},
        equivalents={"opaque request token": implementation("equivalent")},
    ))
