import asyncio

from preview import Preview


def test_earlier_navigation_finishes_last():
    async def run():
        panel = Preview()

        async def load_news(page):
            return "news headline"

        async def load_home(page):
            await panel.refresh("news", load_news)
            return "home headline"

        await panel.refresh("home", load_home)
        assert panel.text == "news headline"

    asyncio.run(run())
