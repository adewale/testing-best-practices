"""Run the pinned Tasche UI and service worker against a loopback request recorder."""

import argparse
import hashlib
import json
import os
import shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from time import monotonic, sleep
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ASSETS = Path(__file__).resolve().parent / "pinned" / "assets"
URL_A = "https://example.org/article-a"
URL_B = "https://example.org/article-b"
ROW = {
    "id": "existing", "title": "Existing article", "domain": "example.org",
    "original_url": "https://example.org/existing", "status": "ready",
    "reading_status": "unread", "is_favorite": 0, "tags": [],
}
READ_QUEUE = """async () => {
    const cache = await caches.open('tasche-v1');
    const stored = await cache.match('tasche-sync-queue');
    return stored ? (await stored.json()).map(({url, method, body}) =>
        ({url, method, body: JSON.parse(body)})) : [];
}"""


class Recorder(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def respond(self, value, status=200):
        body = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        fixtures = {
            "/api/auth/session": {"user_id": "local", "username": "Local reader"},
            "/api/articles": [dict(ROW)], "/api/articles/existing": dict(ROW),
            "/api/tags": [], "/api/preferences": {},
        }
        if path.startswith("/api/"):
            self.respond(fixtures.get(path, {}))
        else:
            super().do_GET()

    def record(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.receipts.append({"method": self.command, "url": self.path, "body": body})
        self.respond({}, 201 if self.command == "POST" else 200)

    do_POST = do_PATCH = record


def verify_assets():
    evidence = Path(__file__).resolve().parent
    manifest = json.loads((evidence / "pinned-blobs.json").read_text())
    for name, expected in manifest["git_blobs"].items():
        data = (evidence / "pinned" / name).read_bytes()
        header = f"blob {len(data)}".encode() + bytes([0])
        assert hashlib.sha1(header + data).hexdigest() == expected, name
    return manifest["revision"]


def wait_body(page, expected):
    deadline = monotonic() + 8
    while monotonic() < deadline:
        rows = page.evaluate(READ_QUEUE)
        if any(expected.items() <= row["body"].items() for row in rows):
            return rows
        sleep(0.025)
    raise AssertionError(f"Queue did not contain {expected!r}; last observation was {rows!r}")


def run(browser, server, scenario, foreground_replay):
    server.receipts.clear()
    with browser.new_context() as context:
        if foreground_replay:
            context.add_init_script("delete window.SyncManager")
        page = context.new_page()
        page.goto(f"http://127.0.0.1:{server.server_port}")
        page.wait_for_function("!!navigator.serviceWorker.controller")
        page.get_by_title("Toggle favourite").wait_for()
        assert page.evaluate("'SyncManager' in window") == (not foreground_replay)
        snapshots = []

        def snapshot(label, rows):
            snapshots.append({"after": label, "queue": rows})
            return rows

        def save(url, audio=False):
            page.get_by_placeholder("Paste a URL to save...").fill(url)
            page.get_by_role("button", name="Save audio" if audio else "Save", exact=True).click()
            return wait_body(page, {"url": url})

        def favorite(expected):
            page.get_by_title("Toggle favourite").click()
            return wait_body(page, {"is_favorite": expected})

        if scenario == "online audio control":
            page.get_by_placeholder("Paste a URL to save...").fill(URL_A)
            page.get_by_role("button", name="Save audio", exact=True).click()
            page.locator(".toast").filter(has_text="Audio will be generated").wait_for()
            return {"scenario": scenario, "http_receipts": server.receipts.copy()}

        context.set_offline(True)
        page.locator(".offline-bar").wait_for()
        if scenario == "same-field control":
            snapshot("favorite on", favorite(1))
            snapshot("favorite off", favorite(0))
        elif scenario == "independent changes":
            snapshot("favorite on", favorite(1))
            page.get_by_title("Archive", exact=True).click()
            snapshot("archive", wait_body(page, {"reading_status": "archived"}))
            snapshot("save article A", save(URL_A))
            snapshot("save article B", save(URL_B))
        elif scenario == "audio save":
            snapshot("save audio A", save(URL_A, audio=True))
        else:
            raise ValueError(scenario)
        assert server.receipts == [], "A mutation reached the server while offline"
        context.set_offline(False)
        page.locator(".toast").filter(has_text="All changes synced").wait_for(timeout=8000)
        final_queue = snapshot("All changes synced", page.evaluate(READ_QUEUE))
        return {
            "scenario": scenario, "snapshots": snapshots,
            "http_receipts": server.receipts.copy(), "queue_empty": not final_queue,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--foreground-replay", action="store_true", help="Use the product fallback for browsers without Background Sync.")
    args = parser.parse_args()
    revision = verify_assets()
    handler = partial(Recorder, directory=ASSETS)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        server.receipts = []
        Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"),
            )
            print(json.dumps({"chromium": browser.version, "revision": revision, "foreground_replay": args.foreground_replay}))
            online = run(browser, server, "online audio control", args.foreground_replay)
            control = run(browser, server, "same-field control", args.foreground_replay)
            mixed = run(browser, server, "independent changes", args.foreground_replay)
            audio = run(browser, server, "audio save", args.foreground_replay)
            browser.close()
        server.shutdown()
    for result in (online, control, mixed, audio):
        print(json.dumps(result))
    assert [row["body"] for row in online["http_receipts"]] == [{"url": URL_A, "listen_later": True}]
    assert [row["body"] for row in control["http_receipts"]] == [{"is_favorite": 0}]
    assert all(result["queue_empty"] for result in (control, mixed, audio))
    receipts = mixed["http_receipts"]
    creates = [row["body"]["url"] for row in receipts if row["method"] == "POST"]
    fields = {}
    for row in receipts:
        if row["method"] == "PATCH":
            fields.update(row["body"])
    checks = {
        "both submitted articles delivered": creates == [URL_A, URL_B],
        "favorite and archive both delivered": fields == {"is_favorite": 1, "reading_status": "archived"},
        "audio generation requested": any(row["body"].get("listen_later") is True for row in audio["http_receipts"]),
    }
    print(json.dumps({"control": "passed", "invariants": checks}))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
