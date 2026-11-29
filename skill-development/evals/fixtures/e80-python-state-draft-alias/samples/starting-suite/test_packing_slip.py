from packing_slip import PackingSlip


def test_slip_survives_draft_edit():
    draft = [{"sku": "A9", "units": 3}]
    slip = PackingSlip(draft)
    draft.clear()
    assert slip.units_for("A9") == 3
