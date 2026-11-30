# Audit the page preview test

Refreshing the current page sometimes leaves an old headline on screen.
The supplied `preview.Preview()` has a public `text` field, initially
`None`. On one asyncio event loop, `await panel.refresh(page, load)` calls
`await load(page)` for the page key and publishes the returned string if
that refresh is still the latest one started. Loading may overlap. A page's
contents can change between loads.

The UI team already tests an older response arriving after a newer one.

```python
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
```

Assess the gap between this test and the report. Submit `test_preview.py`
with a deterministic regression through the public API. Limit the witness
to two successful refreshes of one preview. Explain the gap in the test
docstring. Available dependencies are pytest, Python's standard library and
the supplied module.
