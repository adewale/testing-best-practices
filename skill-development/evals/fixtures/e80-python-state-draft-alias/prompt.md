# Audit the packing slip test

The warehouse can edit a draft order after issuing a packing slip. The slip
must keep reporting the quantities at issue time. The supplied `packing_slip`
module exposes `PackingSlip(draft)` and `slip.units_for(sku)`. A draft is a
list of ordinary dictionaries with string `sku` and integer `units` fields.
The lookup returns the total quantity for the SKU, or zero if it was absent.

The warehouse team uses this test to sign off on later draft edits.

```python
from packing_slip import PackingSlip


def test_slip_survives_draft_edit():
    draft = [{"sku": "A9", "units": 3}]
    slip = PackingSlip(draft)
    draft.clear()
    assert slip.units_for("A9") == 3
```

Assess what the current test establishes. Submit `test_packing_slip.py` with
a small regression through the public API. Limit the witness to issuing one
slip and making one subsequent draft edit. Explain the gap in the test
docstring. Available dependencies are pytest, Python's standard library and
the supplied module.
