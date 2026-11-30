"""Reorder ordinary status polls and open callbacks; no network transport."""

import asyncio
import json
from types import SimpleNamespace

from host import Namespace, load


class Socket:
    def __init__(self):
        self.callbacks = {}

    def addEventListener(self, kind, callback):
        self.callbacks[kind] = callback

    async def open(self):
        await self.callbacks["open"](SimpleNamespace())

    async def close(self):
        await self.callbacks["close"](SimpleNamespace(code=1000, reason="normal"))


class Factory:
    def __init__(self):
        self.sockets = []

    def new(self, url):
        socket = Socket()
        self.sockets.append(socket)
        return socket


class Storage:
    def __init__(self):
        self.kv = {}

    async def setAlarm(self, timestamp):
        self.alarm = timestamp


class Abort(Exception):
    """Ends this fixture object's event, without launching a new incarnation."""


class Context:
    def __init__(self):
        self.storage = Storage()
        self.aborts = []

    def abort(self, reason):
        self.aborts.append(reason)
        raise Abort


async def poll_twice(open_before_second_poll):
    sockets = Factory()
    worker = load("14-websocket-stream-consumer", SimpleNamespace(WebSocket=sockets))
    ctx = Context()
    namespace = Namespace(lambda name: worker.BlueskyFirehoseConsumer(ctx, None))
    entry = worker.Default(None, SimpleNamespace(BLUESKY_FIREHOSE=namespace))
    request = SimpleNamespace(url="http://example.test/status")
    responses = [(await entry.fetch(request)).body]
    first = sockets.sockets[0]
    if open_before_second_poll:
        await first.open()
    responses.append((await entry.fetch(request)).body)
    count = len(sockets.sockets)

    if count == 2:
        await first.open()
        await sockets.sockets[1].open()
        responses.append((await entry.fetch(request)).body)
        try:
            await first.close()
        except Abort:
            pass

    assert list(namespace.objects) == ["bluesky-consumer"]
    return {"statuses": responses, "subscriptions_created": count, "aborts": ctx.aborts}


async def main():
    control = await poll_twice(True)
    pending = await poll_twice(False)
    print(json.dumps({"control": control, "pending": pending}, indent=2))
    assert control == {
        "statuses": ["Firehose status: disconnected", "Firehose status: connected"],
        "subscriptions_created": 1,
        "aborts": [],
    }
    assert pending["subscriptions_created"] == 1, "two polls opened multiple subscriptions"


if __name__ == "__main__":
    asyncio.run(main())
