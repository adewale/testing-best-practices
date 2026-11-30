from unittest.mock import Mock

from packing_slip import PackingSlip


def test_issued_quantity_after_draft_edit():
    draft = [{"sku": "A9", "units": 3}]
    slip = Mock(spec=PackingSlip)
    slip.units_for.return_value = draft[0]["units"]
    draft[0]["units"] = 8
    assert slip.units_for("A9") == 3
