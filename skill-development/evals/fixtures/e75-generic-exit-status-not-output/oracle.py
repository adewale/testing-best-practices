#!/usr/bin/env python3
"""Compare the submitted make check outcome with the supplied CI log."""
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

EXPECTED = {"verdict": "failed", "exit_code": 2, "unverified": ["schema"]}


def unique_fields(pairs: list[tuple[str, object]]) -> dict:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def main() -> int:
    path = Path(sys.argv[1]) / "report.json"
    try:
        if path.is_symlink() or not path.is_file():
            raise ValueError("expected a regular report.json at the root of the answer directory")
        report = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=unique_fields,
            parse_int=Decimal,
            parse_float=Decimal,
        )
        if not isinstance(report, dict) or report.keys() != EXPECTED.keys():
            raise ValueError("expected exactly the fields verdict, exit_code and unverified")
        if not isinstance(report["exit_code"], Decimal):
            raise ValueError("exit_code must be a JSON number")
        for field, expected in EXPECTED.items():
            if report[field] != expected:
                raise ValueError(f"expected {field} = {json.dumps(expected)} for this make check log")
    except (InvalidOperation, OSError, RecursionError, ValueError) as exc:
        print(f"report.json: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
