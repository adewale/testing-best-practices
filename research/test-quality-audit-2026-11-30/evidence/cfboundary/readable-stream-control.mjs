import assert from "node:assert/strict";

const body = new ReadableStream({
  start(controller) {
    controller.enqueue(new Uint8Array([65]));
    controller.enqueue(new Uint8Array([66]));
    controller.close();
  },
});

assert.equal(body.locked, false);
const reader = body.getReader();
assert.equal(body.locked, true);
assert.deepEqual((await reader.read()).value, new Uint8Array([65]));
reader.releaseLock();
assert.equal(body.locked, false);
const nextReader = body.getReader();
nextReader.releaseLock();
console.log("Read A, released the lock, and acquired a new reader for the same stream.");
