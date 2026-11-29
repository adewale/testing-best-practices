"""Serve the example to Chromium over loopback and change rooms once."""

import asyncio
import json
import shutil
from collections import Counter
from types import SimpleNamespace

from aiohttp import WSMsgType, web
from playwright.async_api import async_playwright, expect

from host import Namespace, load


class Peer:
    def __init__(self):
        self.pending = []
        self.wire = None

    def send(self, text):
        self.pending.append(text)

    async def flush(self):
        if self.wire is not None:
            while self.pending:
                await self.wire.send_str(self.pending.pop(0))

    def close(self, code, reason):
        # The transport adapter has already received the peer's close.
        self.close_reply = (code, reason)


class Pair:
    def object_values(self):
        server = Peer()
        return SimpleNamespace(server=server), server


class RoomState:
    def __init__(self, name):
        self.name = name
        self.peers = []

    def acceptWebSocket(self, peer):
        peer.state = self
        self.peers.append(peer)

    def getWebSockets(self):
        return list(self.peers)


async def main():
    worker = load("15-chatroom", SimpleNamespace(WebSocketPair=SimpleNamespace(new=Pair)))
    rooms = Namespace(lambda name: worker.Chatroom(RoomState(name), None))
    entry = worker.Default(None, SimpleNamespace(CHATROOM=rooms))
    opened = asyncio.Queue()
    received = Counter()

    async def handle(request):
        result = await entry.fetch(
            SimpleNamespace(url=str(request.url), headers=request.headers)
        )
        if result.status != 101:
            return web.Response(text=result.body, headers=result.headers, status=result.status)
        wire = web.WebSocketResponse()
        await wire.prepare(request)
        peer = result.web_socket.server
        peer.wire = wire
        room = rooms.get(peer.state.name)
        try:
            await peer.flush()
            opened.put_nowait(peer.state.name)
            async for frame in wire:
                if frame.type == WSMsgType.TEXT:
                    received[peer.state.name] += 1
                    await room.webSocketMessage(peer, frame.data)
                    for recipient in peer.state.getWebSockets():
                        await recipient.flush()
        finally:
            peer.state.peers.remove(peer)
            await room.webSocketClose(peer, wire.close_code or 1000, "", True)
        return wire

    app = web.Application()
    app.router.add_route("*", "/{path:.*}", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    base = f"http://127.0.0.1:{runner.addresses[0][1]}/"
    try:
        async with async_playwright() as engine:
            browser = await engine.chromium.launch(executable_path=shutil.which("chromium"))
            try:
                page = await browser.new_page()
                await page.goto(base)
                assert await asyncio.wait_for(opened.get(), 5) == "general"
                welcome = page.get_by_text("Connected to chatroom", exact=True)
                await expect(welcome).to_have_count(1)

                async def post_once(text, expected_copies):
                    await page.locator("#messageInput").fill(text)
                    await page.locator("#sendButton").click()
                    rows = page.get_by_text(text, exact=True)
                    await expect(rows).to_have_count(expected_copies)
                    return await rows.count()

                first_copies = await post_once("control in general", 1)
                await page.evaluate("location.hash = 'harbor'")
                assert await asyncio.wait_for(opened.get(), 5) == "harbor"
                # Allow the shipped three-second retry to fire in a real browser.
                try:
                    assert await asyncio.wait_for(opened.get(), 5) == "harbor"
                except TimeoutError:
                    pass
                live = len(rooms.get("harbor").state.getWebSockets())
                await expect(welcome).to_have_count(live)
                copies = await post_once("one post in harbor", live)
                observation = {
                    "control": {"received": received["general"], "displayed": first_copies},
                    "room_change": {
                        "live_connections": live,
                        "received": received["harbor"],
                        "displayed": copies,
                    },
                }
                print(json.dumps(observation, indent=2))
            finally:
                await browser.close()
    finally:
        await runner.cleanup()

    assert observation["control"] == {"received": 1, "displayed": 1}
    assert copies == received["harbor"] == 1, "one chat submission was displayed more than once"


if __name__ == "__main__":
    asyncio.run(main())
