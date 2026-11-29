import asyncio

from ledger import Account


def test_simultaneous_credits():
    async def run():
        account = Account()

        async def approve(amount):
            return

        await asyncio.gather(account.credit(2, approve), account.credit(5, approve))
        assert account.balance == 7

    asyncio.run(run())
