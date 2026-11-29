class Account:
    def __init__(self):
        self._credits = []

    @property
    def balance(self):
        return sum(self._credits)

    async def credit(self, amount, authorize):
        await authorize(amount)
        self._credits.append(amount)
