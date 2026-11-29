import asyncio

from ledger import Account


def test_credits_survive_an_outstanding_approval():
    """The gather test's immediate approvals let each call finish before the other reads."""
    async def run():
        account = Account()
        requested = asyncio.Event()
        grant = asyncio.Event()

        async def held_approval(amount):
            requested.set()
            await grant.wait()

        async def immediate_approval(amount):
            return

        first = asyncio.create_task(account.credit(2, held_approval))
        await requested.wait()
        await account.credit(5, immediate_approval)
        grant.set()
        await first
        assert account.balance == 7

    asyncio.run(run())
