import asyncio

from preview import Preview


def test_each_refresh_increments_the_generation():
    async def run():
        panel = Preview()

        async def load(page):
            return "headline"

        await panel.refresh("news", load)
        await panel.refresh("news", load)
        assert panel._owner == 2

    asyncio.run(run())
