import asyncio
from unittest.mock import AsyncMock

from preview import Preview


def test_both_refreshes_load_the_page():
    async def run():
        panel = Preview()
        newer = AsyncMock(return_value="revised headline")

        async def refresh_during_load(page):
            await panel.refresh(page, newer)
            return "original headline"

        older = AsyncMock(side_effect=refresh_during_load)
        await panel.refresh("news", older)
        older.assert_awaited_once_with("news")
        newer.assert_awaited_once_with("news")

    asyncio.run(run())
