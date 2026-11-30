"""Run against a checkout of the pinned source. All HTTP is intercepted locally."""

import argparse
import asyncio
import base64
import json
import shutil
import struct
import zlib
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import async_playwright, expect


def png(red, green, blue):
    def chunk(kind, payload):
        return (
            struct.pack(">I", len(payload))
            + kind + payload
            + struct.pack(">I", zlib.crc32(kind + payload))
        )

    header = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    pixels = zlib.compress(bytes([0, red, green, blue]))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", pixels) + chunk(b"IEND", b"")


IMAGES = {"A": png(220, 40, 40), "B": png(40, 40, 220)}
INPUTS = {
    label: "data:image/png;base64," + base64.b64encode(image).decode()
    for label, image in IMAGES.items()
}
ORIGIN = "https://lempicka.test"
OUTPUTS = {label: f"{ORIGIN}/result-{label}.png" for label in IMAGES}


async def exercise(browser, html, overlap):
    context = await browser.new_context(service_workers="block")
    page = await context.new_page()
    started = {label: asyncio.Event() for label in IMAGES}
    release = {label: asyncio.Event() for label in IMAGES}

    async def handle(route):
        path = urlparse(route.request.url).path
        if path == "/":
            await route.fulfill(content_type="text/html", body=html)
        elif path == "/health":
            await route.fulfill(json={"ok": True, "checks": {"worker": True, "replicate": True}})
        elif path == "/feed":
            await route.fulfill(json={"images": []})
        elif path == "/transform":
            value = route.request.post_data_json["image"]
            label = next(key for key in INPUTS if INPUTS[key] == value)
            started[label].set()
            await release[label].wait()
            await route.fulfill(json={"output": OUTPUTS[label]})
        elif route.request.url in OUTPUTS.values():
            label = next(key for key in OUTPUTS if OUTPUTS[key] == route.request.url)
            await route.fulfill(content_type="image/png", body=IMAGES[label])
        else:
            await route.abort()

    await context.route("**/*", handle)
    await page.goto(ORIGIN)

    async def select(label, selector):
        async with page.expect_file_chooser() as chooser:
            await page.locator(selector).click()
        await (await chooser.value).set_files(
            {"name": f"{label}.png", "mimeType": "image/png", "buffer": IMAGES[label]}
        )
        await asyncio.wait_for(started[label].wait(), timeout=5)
        await expect(page.locator("#originalPreview")).to_have_attribute("src", INPUTS[label])

    async def finish(label):
        release[label].set()
        await expect(page.locator("#resultPreview")).to_have_attribute("src", OUTPUTS[label])
        await expect(page.locator("#downloadLink")).to_have_attribute("href", OUTPUTS[label])
        await expect(page.locator("#downloadLink")).to_be_visible()
        await expect(page.locator("#status")).to_have_text("Transformation complete!")

    await select("A", "#uploadBtn")
    await expect(page.locator("#uploadBtn")).to_be_disabled()
    if not overlap:
        await finish("A")
    await select("B", "#uploadArea")
    await finish("B")
    if overlap:
        await finish("A")

    original = await page.locator("#originalPreview").get_attribute("src")
    result = await page.locator("#resultPreview").get_attribute("src")
    download = await page.locator("#downloadLink").get_attribute("href")
    observed = {
        "original": next(label for label in INPUTS if INPUTS[label] == original),
        "result": next(label for label in OUTPUTS if OUTPUTS[label] == result),
        "download": next(label for label in OUTPUTS if OUTPUTS[label] == download),
    }
    await context.close()
    return observed


async def main(source):
    html = (source / "src/index.html").read_bytes()
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(executable_path=shutil.which("chromium"))
        print(f"Chromium {browser.version}")
        for overlap in (False, True):
            observed = await exercise(browser, html, overlap)
            print(json.dumps({"overlap": overlap, **observed}))
            expected = "A" if overlap else "B"
            assert observed == {"original": "B", "result": expected, "download": expected}
        await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    asyncio.run(main(parser.parse_args().source))
