import pytest

from allocation import split_charge


def test_export_entries():
    lines = [("freight", 6), ("wrapping", 2), ("waiver", 0)]
    assert split_charge(40, iter(lines)) == {
        "wrapping": 10,
        "freight": 30,
        "waiver": 0,
    }


def test_small_charge():
    assert split_charge(1, [("design", 5), ("print", 2)]) == {
        "design": 1,
        "print": 0,
    }


def test_shared_charge():
    assert split_charge(5, [("A", 1), ("B", 1)]) == {"A": 3, "B": 2}


def test_zero_charge():
    assert split_charge(0, [("assembly", 4)]) == {"assembly": 0}


@pytest.mark.parametrize(
    "cents, lines",
    [
        (1, []),
        (1, [("cut", 0)]),
        (-1, [("cut", 2)]),
        (1, [("cut", -2), ("pack", 3)]),
        (1, [("cut", 1), ("cut", 2)]),
    ],
)
def test_invalid_invoice(cents, lines):
    with pytest.raises(ValueError):
        split_charge(cents, lines)
