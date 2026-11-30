"""Replay the public search page with a controlled provider response, entirely offline."""

import asyncio
import json
import re
import shutil
import sys
from pathlib import Path

import yaml
from playwright.async_api import async_playwright


PAGE = "http://site.invalid/search.html"
LOADER = "http://www.google.com/jsapi"
READY_TEXT = "Local search widget rendered"

# This double supplies just the provider methods that the pinned page calls.
PROVIDER = """
window.google = {
  loader: {themes: {MINIMALIST: 'minimalist'}},
  load() {},
  setOnLoadCallback(callback) { window.addEventListener('load', callback); },
  search: {
    Search: {FILTERED_CSE_RESULTSET: 'filtered'},
    DrawOptions: class { setAutoComplete() {} },
    CustomSearchControl: class {
      setResultSetSize() {}
      draw(elementId) {
        document.getElementById(elementId).textContent = 'Local search widget rendered';
      }
    }
  }
};
"""


def page_bytes(source):
    for rule in yaml.safe_load((source / 'app.yaml').read_bytes())['handlers']:
        match = re.fullmatch(rule['url'], '/search.html')
        if match:
            filename = match.expand(rule['static_files'])
            assert filename == 'static/search.html'
            assert re.fullmatch(rule['upload'], filename)
            return (source / filename).read_bytes()
    raise ValueError('The configured search route was missing')


async def observe(browser, html, *, fail):
    context = await browser.new_context(service_workers='block')
    page = await context.new_page()
    script_requested, release = asyncio.Event(), asyncio.Event()
    errors, failures = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('requestfailed', lambda request: failures.append([request.url, request.failure]))

    async def intercept(route):
        if route.request.url == PAGE:
            await route.fulfill(content_type='text/html', body=html)
        elif route.request.url == LOADER:
            script_requested.set()
            await release.wait()
            if fail:
                await route.abort('connectionreset')
            else:
                await route.fulfill(content_type='text/javascript', body=PROVIDER)
        else:
            await route.abort()

    await context.route('**/*', intercept)
    navigation = asyncio.create_task(page.goto(PAGE, wait_until='load', timeout=10000))
    try:
        await asyncio.wait_for(script_requested.wait(), timeout=5)
        before = await page.locator('#cse').inner_text(timeout=3000)
        release.set()
        await navigation
        after = await page.locator('#cse').inner_text(timeout=3000)
        state = await page.evaluate('document.readyState')
        return dict(before=before, after=after, document=state, errors=errors, failures=failures)
    finally:
        release.set()
        await context.close()


async def main(source):
    html = page_bytes(source)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            executable_path=shutil.which('chromium'),
            args=['--disable-background-networking', '--host-resolver-rules=MAP * ~NOTFOUND'],
        )
        print('Chromium', browser.version)
        available = await observe(browser, html, fail=False)
        failed = await observe(browser, html, fail=True)
        await browser.close()

    print('provider control', json.dumps(available, sort_keys=True))
    print('provider reset', json.dumps(failed, sort_keys=True))
    assert available['before'] == failed['before'] == 'Loading'
    assert available['after'] == READY_TEXT and not available['errors'] and not available['failures']
    assert failed['document'] == 'complete' and failed['failures'] == [[LOADER, 'net::ERR_CONNECTION_RESET']]
    if failed['after'] == 'Loading':
        return 'FAIL: the loader request failed, but the page still says Loading'
    return 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main(Path(sys.argv[1]))))
