import asyncio

from preview import Preview


def test_an_older_revision_cannot_overwrite_a_refresh():
    """The navigation test gave each request its own page key. Refreshes can reuse a key."""
    async def run():
        panel = Preview()
        requested = asyncio.Event()
        first_reply = asyncio.get_running_loop().create_future()

        async def load_first(page):
            requested.set()
            return await first_reply

        async def load_second(page):
            return "revised headline"

        first = asyncio.create_task(panel.refresh("news", load_first))
        await requested.wait()
        await panel.refresh("news", load_second)
        first_reply.set_result("original headline")
        await first
        assert panel.text == "revised headline"

    asyncio.run(run())
