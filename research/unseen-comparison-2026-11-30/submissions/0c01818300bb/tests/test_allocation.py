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


def test_two_remaining_cents_go_to_the_largest_fractions():
    lines = [("design", 5), ("print", 2), ("waiver", 0), ("binding", 3)]
    # The exact shares are 6.5, 2.6, 0 and 3.9 cents, in input order.
    assert split_charge(13, lines) == {
        "design": 6,
        "print": 3,
        "waiver": 0,
        "binding": 4,
    }


def test_shared_charge():
    assert split_charge(5, [("A", 1), ("B", 1)]) == {"A": 3, "B": 2}


@pytest.mark.parametrize(
    "lines, expected",
    [
        # Zinc and brass have shares of 0.5 and 1.5 in both permutations.
        ([("zinc", 1), ("brass", 3)], {"zinc": 1, "brass": 1}),
        ([("brass", 3), ("zinc", 1)], {"zinc": 0, "brass": 2}),
        ([("zinc", 1), ("copper", 1), ("brass", 1)], {"zinc": 1, "copper": 1, "brass": 0}),
    ],
    ids=["smaller-basis-first", "larger-basis-first", "two-of-three-tied"],
)
def test_input_order_decides_which_tied_lines_receive_a_cent(lines, expected):
    assert split_charge(2, lines) == expected


def test_one_extra_cent_distinguishes_nearly_equal_large_bases():
    basis = 2**60
    lines = [("first", basis), ("second", basis + 1)]
    # The charge exceeds the sum of the bases by one cent. Each floor equals
    # its basis, and the second line has the larger exact fraction.
    assert split_charge(2 * basis + 2, lines) == {
        "first": basis,
        "second": basis + 2,
    }


def test_zero_charge():
    lines = [("assembly", 4), ("waiver", 0)]
    assert split_charge(0, lines) == {"assembly": 0, "waiver": 0}


@pytest.mark.parametrize("cents", [0, 1])
@pytest.mark.parametrize(
    "lines",
    [
        [],
        [("cut", 0)],
        [("cut", -2), ("pack", 3)],
        [("cut", 1), ("cut", 2)],
        [("cut", 1), ("pack", 3), ("cut", 2)],
    ],
    ids=["empty", "zero-total", "negative-basis", "adjacent-repeat", "separated-repeat"],
)
def test_invalid_bases(cents, lines):
    with pytest.raises(ValueError):
        split_charge(cents, lines)


def test_negative_charge():
    with pytest.raises(ValueError):
        split_charge(-1, [("cut", 2)])
