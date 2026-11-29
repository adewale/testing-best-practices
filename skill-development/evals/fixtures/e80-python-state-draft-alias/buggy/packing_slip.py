class PackingSlip:
    def __init__(self, draft):
        self._rows = tuple(draft)

    def units_for(self, sku):
        return sum(row["units"] for row in self._rows if row["sku"] == sku)
