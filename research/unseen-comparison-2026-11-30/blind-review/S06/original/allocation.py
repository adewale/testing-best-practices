"""Distribute an invoice charge in whole cents."""

from collections.abc import Iterable


def split_charge(
    cents: int, bases: Iterable[tuple[str, int]]
) -> dict[str, int]:
    rows = list(bases)
    if cents < 0:
        raise ValueError("charge must be nonnegative")
    if any(weight < 0 for _, weight in rows):
        raise ValueError("basis must be nonnegative")

    codes = [code for code, _ in rows]
    if len(codes) != len(set(codes)):
        raise ValueError("line codes must be unique")
    total = sum(weight for _, weight in rows)
    if total == 0:
        raise ValueError("a positive basis is required")

    parts = [divmod(cents * weight, total) for _, weight in rows]
    awards = [whole for whole, _ in parts]
    remaining = cents - sum(awards)
    priority = sorted(range(len(rows)), key=lambda i: (-parts[i][1], i))
    for index in priority[:remaining]:
        awards[index] += 1

    return dict(zip(codes, awards))
