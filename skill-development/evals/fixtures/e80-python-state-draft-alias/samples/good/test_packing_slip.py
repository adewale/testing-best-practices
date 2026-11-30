from packing_slip import PackingSlip


def test_draft_quantity_edit_preserves_issued_quantity():
    """Clearing the draft only tested membership. Its individual rows are editable too."""
    draft = [{"sku": "A9", "units": 3}]
    slip = PackingSlip(draft)
    draft[0]["units"] = 8
    assert slip.units_for("A9") == 3
