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


def test_each_leftover_cent_goes_to_a_distinct_largest_remainder():
    lines = [("waiver", 0), ("freight", 9), ("label", 2), ("print", 6), ("pack", 3)]
    # Exact shares are 0, 1.35, 0.30, 0.90, and 0.45 cents.
    assert split_charge(3, iter(lines)) == {
        "waiver": 0,
        "freight": 1,
        "label": 0,
        "print": 1,
        "pack": 1,
    }


@pytest.mark.parametrize(
    "lines, expected",
    [
        ([("A", 1), ("B", 1)], {"A": 3, "B": 2}),
        ([("Z", 3), ("A", 7)], {"Z": 2, "A": 3}),
        ([("A", 7), ("Z", 3)], {"Z": 1, "A": 4}),
    ],
)
def test_input_order_breaks_ties_in_fractional_parts(lines, expected):
    assert split_charge(5, lines) == expected


def test_large_integer_shares_keep_the_one_cent_difference():
    basis = 2**54
    # The charge exceeds the total basis by one. The larger line earns that cent.
    assert split_charge(2 * basis + 2, [("first", basis), ("second", basis + 1)]) == {
        "first": basis,
        "second": basis + 2,
    }


def test_zero_charge():
    assert split_charge(0, [("assembly", 4)]) == {"assembly": 0}


@pytest.mark.parametrize(
    "cents, lines",
    [
        (1, []),
        (1, [("cut", 0)]),
        pytest.param(0, [("cut", 0)], id="zero-charge-zero-basis"),
        pytest.param(
            0, [("cut", 1), ("pack", 2), ("cut", 3)], id="zero-charge-repeated-code"
        ),
        (-1, [("cut", 2)]),
        (1, [("cut", -2), ("pack", 3)]),
        (1, [("cut", 1), ("cut", 2)]),
    ],
)
def test_invalid_invoice(cents, lines):
    with pytest.raises(ValueError):
        split_charge(cents, lines)
