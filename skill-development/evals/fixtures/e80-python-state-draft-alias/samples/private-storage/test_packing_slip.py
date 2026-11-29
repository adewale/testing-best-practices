from packing_slip import PackingSlip


def test_slip_owns_a_copy_of_the_draft_row():
    draft = [{"sku": "A9", "units": 3}]
    slip = PackingSlip(draft)
    assert slip._rows[0] is not draft[0]
