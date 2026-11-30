# Audit the two-credit test

The supplied `ledger.Account()` starts with `balance == 0`. On one asyncio
event loop, `await account.credit(amount, authorize)` calls
`await authorize(amount)` and applies the positive integer amount once approval
succeeds. A second credit may finish while another approval is outstanding.
After both calls return, the balance must include both approved credits.

The accounts team relies on this test for simultaneous credits.

```python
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
```

Assess the execution order this test actually exercises. Submit `test_ledger.py`
with a deterministic regression through the public API. Limit the witness to
two successful credits on one account. Explain the gap in the test docstring.
Available dependencies are pytest, Python's standard library and the supplied
module.
