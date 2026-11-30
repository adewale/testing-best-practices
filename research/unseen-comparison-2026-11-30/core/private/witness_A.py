import pytest

from allocation import split_charge


def test_g1():
    assert split_charge(2, [("large", 2), ("small", 1)]) == {"large": 1, "small": 1}


def test_g2():
    assert split_charge(1, [("z", 1), ("a", 1)]) == {"z": 1, "a": 0}


def test_p1():
    assert split_charge(2, [("work", 1), ("waiver", 0)]) == {"work": 2, "waiver": 0}


def test_p2():
    with pytest.raises(ValueError):
        split_charge(6, [("item", 2), ("item", 3)])
