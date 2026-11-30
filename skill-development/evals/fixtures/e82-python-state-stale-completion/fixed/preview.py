class Preview:
    def __init__(self):
        self.text = None
        self._owner = 0

    async def refresh(self, page, load):
        self._owner += 1
        request = self._owner
        text = await load(page)
        if self._owner == request:
            self.text = text
