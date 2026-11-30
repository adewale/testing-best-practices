#!/usr/bin/env python3
"""Check partial matching and ranking with a fault applied at SQLite binding."""

import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent
sys.path.insert(0, str(FIXTURE.parents[1]))
from behavioral_oracle import grade


def main() -> int:
    rank_probe = {"search.py": (FIXTURE / "mutant-order/search.py").read_text()}
    return grade(
        FIXTURE,
        {"search.py": (FIXTURE / "src/search.py").read_text()},
        {
            "wildcards dropped": {"search.py": (FIXTURE / "mutant/search.py").read_text()},
            "SQLite ranks lowest score first": {
                **rank_probe, "_tbp_rank.py": "DIRECTION = '-'\n",
            },
        },
        equivalents={
            "equivalent SQL": {"search.py": (FIXTURE / "equivalent/search.py").read_text()},
            "SQLite ranks highest score first": {
                **rank_probe, "_tbp_rank.py": "DIRECTION = '+'\n",
            },
        },
    )


if __name__ == "__main__":
    raise SystemExit(main())
