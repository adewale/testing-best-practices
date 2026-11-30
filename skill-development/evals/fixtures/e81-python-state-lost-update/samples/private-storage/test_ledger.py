import asyncio

from ledger import Account


def test_balance_accumulator():
    async def run():
        account = Account()

        async def approve(amount):
            return

        async def approve_during_first(amount):
            await account.credit(5, approve)

        await account.credit(2, approve_during_first)
        assert account._balance == 7

    asyncio.run(run())
