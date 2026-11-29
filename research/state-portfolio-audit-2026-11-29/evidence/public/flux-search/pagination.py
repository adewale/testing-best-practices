"""Compare the search URL with the results rendered by the pinned frontend."""

import argparse
import json
import mimetypes
import shutil
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright


def response(query, number):
    issues = range(1 + 20 * (number - 1), 1 + 20 * number)
    return {
        "parsed_query": {"free_text": query, "phrases": [], "filters": {}},
        "applied_filters": [],
        "total_hits": 40,
        "year_distribution": {},
        "quarter_distribution": {},
        "section_facets": {},
        "results": [
            {
                "issue_id": str(i),
                "issue_number": i,
                "title": f"{query} result {i}",
                "published_at": "2026-01-01",
                "snippet": query,
                "snippet_section": "lead_essay",
                "confidence": "high",
                "canonical_url": f"https://example.invalid/{i}",
                "matched_by": ["fts"],
                "topics": [],
            }
            for i in issues
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="checkout of adewale/flux-search at the reported revision")
    parser.add_argument("--chromium", default=shutil.which("chromium"))
    args = parser.parse_args()
    frontend = args.source / "frontend"
    requests = []
    origin = "http://flux.test"

    def fulfill(route):
        url = urlsplit(route.request.url)
        if url.netloc != "flux.test":
            return route.abort()
        if url.path == "/search":
            params = parse_qs(url.query)
            query, number = params["q"][0], int(params["page"][0])
            requests.append([query, number])
            return route.fulfill(json=response(query, number))
        if url.path == "/autocomplete":
            return route.fulfill(json={"suggestions": []})
        asset = frontend / (url.path.lstrip("/") or "index.html")
        if asset.is_file():
            content_type = mimetypes.guess_type(asset.name)[0]
            return route.fulfill(path=asset, content_type=content_type)
        return route.fulfill(status=404)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(service_workers="block")
        page.route("**/*", fulfill)
        page.goto(origin + "/?q=trust")
        first = page.locator(".result-title").first
        expect(first).to_have_text("trust result 1")
        page.get_by_role("button", name="Next →").click()
        expect(first).to_have_text("trust result 21")

        def snapshot():
            params = parse_qs(urlsplit(page.url).query)
            return {
                "query": params["q"][0],
                "url_page": int(params.get("page", ["1"])[0]),
                "visible_pagination": page.locator(".page-info").inner_text(),
                "first_result": first.inner_text(),
                "requests": list(requests),
            }

        before = snapshot()
        search_input = page.locator("#search-input")
        search_input.press("Enter")
        expect(page).to_have_url(origin + "/?q=trust")
        page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
        after = snapshot()

        page.reload()
        expect(first).to_have_text("trust result 1")
        reload_control = snapshot()

        page.get_by_role("button", name="Next →").click()
        expect(first).to_have_text("trust result 21")
        search_input.fill("design")
        search_input.press("Enter")
        expect(first).to_have_text("design result 1")
        change_control = snapshot()
        browser_version = browser.version
        browser.close()

    print(json.dumps({
        "browser": browser_version,
        "after_next": before,
        "after_same_query_submit": after,
        "reload_control": reload_control,
        "changed_query_control": change_control,
    }, indent=2))
    assert reload_control["visible_pagination"] == change_control["visible_pagination"] == "1 / 2"
    assert before["visible_pagination"] == "2 / 2"
    assert (after["visible_pagination"], after["first_result"]) == (
        reload_control["visible_pagination"], reload_control["first_result"]
    ), "Resubmitting the search produced different results from reloading the same URL"


if __name__ == "__main__":
    main()
