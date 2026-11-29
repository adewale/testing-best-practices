class Preview:
    def __init__(self):
        self.text = None
        self._owner = None

    async def refresh(self, page, load):
        request = object()
        self._owner = request
        text = await load(page)
        if self._owner is request:
            self.text = text
