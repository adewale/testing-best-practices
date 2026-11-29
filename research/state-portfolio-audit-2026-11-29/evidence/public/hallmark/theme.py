"""Exercise the published landing page in a fresh local Chromium context per case."""

import argparse
import json
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


ORIGIN = "http://127.0.0.1:4173"
RESOURCES = {
    "/": ("index.html", "text/html"),
    "/js/main.js": ("js/main.js", "text/javascript"),
    **{f"/css/{name}.css": (f"css/{name}.css", "text/css")
       for name in ("tokens", "base", "components", "sections")},
}


def serve(route, site):
    url = urlsplit(route.request.url)
    if f"{url.scheme}://{url.netloc}" == ORIGIN and url.path in RESOURCES:
        filename, mime = RESOURCES[url.path]
        route.fulfill(path=site / filename, content_type=mime)
    else:
        route.abort()


def read_page(page):
    return page.evaluate("""() => ({
        theme: document.documentElement.dataset.theme,
        label: document.querySelector('[data-theme-current]').textContent,
        pressed: [...document.querySelectorAll('[data-theme-btn][aria-pressed="true"]')]
            .map(button => button.dataset.themeBtn),
        heroElements: document.querySelector('[data-slot=hero]').childElementCount,
        footer: document.querySelector('[data-theme-current-foot]')?.textContent ?? null,
        stored: localStorage.getItem('hallmark-theme'),
    })""")


def settled(page):
    page.evaluate("""async () => {
        if (document.activeViewTransition) await document.activeViewTransition.finished;
    }""")


def run_case(browser, site, name, motion, query="", gap=False, press=False, previous_query=""):
    context = browser.new_context(reduced_motion=motion, service_workers="block")
    try:
        context.route("**/*", lambda route: serve(route, site))
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        if previous_query:
            page.goto(f"{ORIGIN}/{previous_query}", wait_until="load")
            assert read_page(page)["stored"] == "midnight"
        page.goto(f"{ORIGIN}/{query}", wait_until="load")
        initial = read_page(page)
        if press:
            assert page.evaluate("'activeViewTransition' in document && typeof document.startViewTransition === 'function'")
            page.evaluate("""() => {
                window.keyObservations = [];
                document.addEventListener('keydown', event => {
                    window.keyObservations.push({
                        key: event.key, trusted: event.isTrusted, timeMs: event.timeStamp,
                        visibleTheme: document.documentElement.dataset.theme
                    });
                }, true);
            }""")
            page.keyboard.press("t")
            if gap:
                settled(page)
            page.keyboard.press("t")
            settled(page)
            keys = page.evaluate("window.keyObservations")
            assert len(keys) == 2 and all(key["trusted"] for key in keys)
            expected = "brutal"
        else:
            keys = []
            expected = "midnight" if query == "?theme=midnight" or previous_query else "specimen"
        final = read_page(page)
        page.locator("[data-theme-trigger]").click()
        opened = page.locator("#theme-dropdown").is_visible()
        passed = (final["theme"] == expected and final["label"] == expected.capitalize()
                  and final["footer"] == expected.capitalize() and final["pressed"] == [expected]
                  and final["stored"] == expected and final["heroElements"] > 0 and opened)
        return {"case": name, "initial": initial, "keys": keys, "expectedTheme": expected,
                "final": final, "pickerOpened": opened, "pageErrors": errors, "pass": passed}
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="site directory of the pinned Hallmark checkout")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=shutil.which("chromium"), args=[
                "--disable-background-networking",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost",
            ],
        )
        cases = [
            run_case(browser, args.site, "recognized deep link", "no-preference", "?theme=midnight"),
            run_case(browser, args.site, "fresh default", "no-preference"),
            run_case(browser, args.site, "unrecognized link with saved Midnight", "no-preference",
                     "?theme=plain", previous_query="?theme=midnight"),
            run_case(browser, args.site, "unrecognized named theme", "no-preference", "?theme=plain"),
            run_case(browser, args.site, "two settled T presses", "no-preference", gap=True, press=True),
            run_case(browser, args.site, "two rapid T presses with reduced motion", "reduce", press=True),
            run_case(browser, args.site, "two rapid T presses", "no-preference", press=True),
        ]
        print(json.dumps({"revision": "9aba10e518a4725dec7fca5e9638490b94aed292",
                          "chromium": browser.version, "cases": cases}, indent=2))
        browser.close()
    return int(any(not case["pass"] for case in cases))


if __name__ == "__main__":
    raise SystemExit(main())
