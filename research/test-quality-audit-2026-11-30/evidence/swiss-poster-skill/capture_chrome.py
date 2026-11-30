#!/usr/bin/env python3
"""Expose local Playwright Chromium DOM/PNG captures to the oracle's browser CLI slot."""

from pathlib import Path
import shutil
import sys
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright


def capture(args):
    file_url = next(arg for arg in args if arg.startswith("file://"))
    size = next(arg.removeprefix("--window-size=") for arg in args if arg.startswith("--window-size="))
    width, height = map(int, size.split(","))
    with sync_playwright() as runner:
        browser = runner.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page(viewport={"width": width, "height": height})
        page.route("**/*", lambda route: route.abort())
        local_fixture = Path(unquote(urlsplit(file_url).path)).read_text(encoding="utf-8")
        page.set_content(local_fixture, wait_until="load")
        if "--dump-dom" in args:
            print(page.content())
        else:
            output = next(arg.removeprefix("--screenshot=") for arg in args if arg.startswith("--screenshot="))
            page.screenshot(path=Path(output))
        browser.close()


if __name__ == "__main__":
    capture(sys.argv[1:])
