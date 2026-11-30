import asyncio
from unittest.mock import AsyncMock

from ledger import Account


def test_each_credit_requests_approval():
    async def run():
        account = Account()
        approve_second = AsyncMock()

        async def approve_during_first(amount):
            await account.credit(5, approve_second)

        approve_first = AsyncMock(side_effect=approve_during_first)
        await account.credit(2, approve_first)
        approve_first.assert_awaited_once_with(2)
        approve_second.assert_awaited_once_with(5)

    asyncio.run(run())
