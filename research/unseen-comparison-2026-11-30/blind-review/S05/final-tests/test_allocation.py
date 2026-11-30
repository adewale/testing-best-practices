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


def test_zero_charge_includes_unweighted_lines():
    lines = [("waiver", 0), ("assembly", 4), ("delivery", 2)]
    assert split_charge(0, lines) == {"waiver": 0, "assembly": 0, "delivery": 0}


@pytest.mark.parametrize(
    "cents, lines",
    [
        (1, []),
        (1, [("cut", 0)]),
        (-1, [("cut", 2)]),
        (1, [("cut", -2), ("pack", 3)]),
        (1, [("cut", 1), ("cut", 2)]),
        pytest.param(0, [], id="zero-charge-empty"),
        pytest.param(0, [("cut", 0), ("pack", 0)], id="zero-charge-all-zero"),
        pytest.param(0, [("cut", 3), ("pack", -1)], id="zero-charge-negative-basis"),
        pytest.param(
            0, [("cut", 1), ("pack", 2), ("cut", 3)], id="zero-charge-repeated-code"
        ),
    ],
)
def test_invalid_invoice(cents, lines):
    with pytest.raises(ValueError):
        split_charge(cents, lines)
