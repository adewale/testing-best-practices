class PackingSlip:
    def __init__(self, draft):
        self._totals = {}
        for row in draft:
            sku = row["sku"]
            self._totals[sku] = self._totals.get(sku, 0) + row["units"]

    def units_for(self, sku):
        return self._totals.get(sku, 0)
