from allocation import split_charge


def test_remaining_cents_go_once_each_to_the_largest_fractions():
    # Exact shares are 6.5, 2.6, 0 and 3.9. Postage and labor earn the two cents.
    lines = [("materials", 5), ("postage", 2), ("waiver", 0), ("labor", 3)]
    assert split_charge(13, lines) == {
        "materials": 6,
        "postage": 3,
        "waiver": 0,
        "labor": 4,
    }


def test_largest_fraction_can_be_less_than_half_a_cent():
    # The exact shares are 4.3, 3.4 and 2.3. Individually rounding loses one cent.
    lines = [("materials", 43), ("labor", 34), ("freight", 23)]
    assert split_charge(10, lines) == {"materials": 4, "labor": 4, "freight": 2}


def test_input_order_breaks_ties_between_different_whole_shares():
    # Every share ends in 3/4. Three cents remain, so the fourth line misses out.
    lines = [("wrap", 3), ("label", 7), ("box", 3), ("card", 7)]
    assert split_charge(5, lines) == {"wrap": 1, "label": 2, "box": 1, "card": 1}
    expected_reversed = {"card": 2, "box": 1, "label": 2, "wrap": 0}
    assert split_charge(5, reversed(lines)) == expected_reversed


def test_one_cent_follows_a_one_unit_basis_difference_at_large_magnitudes():
    basis = 2**60
    assert split_charge(1, [("earlier", basis), ("later", basis + 1)]) == {
        "earlier": 0,
        "later": 1,
    }


def test_large_exact_shares_retain_every_cent():
    half = 2**60 + 3
    lines = [("cut", 1), ("pack", 1)]
    assert split_charge(2 * half, lines) == {"cut": half, "pack": half}
