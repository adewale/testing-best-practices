"""Grade the two-credit witness against a balance, a credit log and a stale writer."""

import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent
sys.path.insert(0, str(FIXTURE.parents[1]))
from behavioral_oracle import grade


def implementation(version):
    module = "ledger.py"
    return {module: (FIXTURE / version / module).read_text()}


if __name__ == "__main__":
    raise SystemExit(grade(
        FIXTURE,
        implementation("fixed"),
        {"stale balance overwrites an approved credit": implementation("buggy")},
        equivalents={"credit log": implementation("equivalent")},
    ))
