"""Exercise the pinned page with all browser requests served or aborted locally."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def visit(counter, city, latitude, longitude, timestamp):
    return {
        "counter": counter,
        "timestamp": timestamp,
        "location": {
            "city": city, "country": "IE", "region": "Leinster", "colo": "DUB",
            "latitude": latitude, "longitude": longitude, "timezone": "Europe/Dublin",
            "postalCode": "Unknown",
        },
    }


payload = {
    "current": visit(3, "Dublin", "53.350", "-6.260", 1_760_000_001_000),
    "previous": visit(2, "Bray", "53.203", "-6.110", 1_760_000_000_000),
}


def observe(browser, html, leaflet, *, load_map, serve_message):
    context = browser.new_context(service_workers="block")
    page = context.new_page()
    messages = []
    failures = []
    page.on("console", lambda msg: failures.append(msg.text) if msg.type == "error" else None)

    def route_request(route):
        url = urlsplit(route.request.url)
        if url.netloc == "fixture.invalid" and url.path == "/":
            route.fulfill(body=html, content_type="text/html")
        elif url.netloc == "fixture.invalid" and url.path == "/message":
            messages.append(url.path)
            if serve_message:
                route.fulfill(json=payload)
            else:
                route.abort("failed")
        elif url.netloc == "unpkg.com" and url.path.endswith("/leaflet.js") and load_map:
            route.fulfill(body=leaflet, content_type="text/javascript")
        else:
            route.abort("failed")

    context.route("**/*", route_request)
    try:
        page.goto("https://fixture.invalid/", wait_until="load")
        if load_map and serve_message:
            page.wait_for_function("document.getElementById('previous-info').textContent.includes('Bray')")
        else:
            page.wait_for_function("document.getElementById('counter-number').textContent === 'Error'")
        result = {
            "message_ok": serve_message,
            "leaflet_version": page.evaluate("globalThis.L?.version ?? null"),
            "counter": page.locator("#counter-number").text_content(),
            "location": page.locator("#current-location").text_content(),
            "data_center": page.locator("#colo").text_content(),
            "distance": page.locator("#distance").text_content(),
            "previous_visible": "Bray" in page.locator("#previous-info").text_content(),
        }
        assert messages == ["/message"], messages
        if serve_message and not load_map:
            assert any("L is not defined" in line for line in failures), failures
        print(json.dumps(result, sort_keys=True))
        return result
    finally:
        context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repository", type=Path)
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    parser.add_argument("--leaflet", type=Path, default=Path("/usr/share/javascript/leaflet/leaflet.js"))
    args = parser.parse_args()
    html = (args.repository / "public/index.html").read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(html)).encode() + b"\0" + html).hexdigest()
    assert blob == "3bb5cb916eb2726906afb2ac01b9db5fe36a516a", blob
    leaflet = args.leaflet.read_bytes()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=args.chromium,
            args=["--disable-background-networking", "--no-proxy-server", "--host-resolver-rules=MAP * ~NOTFOUND"],
        )
        try:
            print("Chromium", browser.version)
            good = observe(browser, html, leaflet, serve_message=True, load_map=True)
            assert good["counter"] == "3" and good["location"] == "Dublin, Leinster, IE" and good["previous_visible"]
            failed_map = observe(browser, html, leaflet, serve_message=True, load_map=False)
            assert failed_map["location"] == "Failed to load data" and not failed_map["previous_visible"]
            assert failed_map["data_center"] == good["data_center"] == "DUB"
            assert failed_map["distance"] == good["distance"]
            failed_request = observe(browser, html, leaflet, serve_message=False, load_map=True)
            assert failed_request["location"] == "Failed to load data" and not failed_request["previous_visible"]
        finally:
            browser.close()
