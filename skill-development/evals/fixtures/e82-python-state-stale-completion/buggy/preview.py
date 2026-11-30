class Preview:
    def __init__(self):
        self.text = None
        self._owner = None

    async def refresh(self, page, load):
        self._owner = page
        text = await load(page)
        if self._owner == page:
            self.text = text
