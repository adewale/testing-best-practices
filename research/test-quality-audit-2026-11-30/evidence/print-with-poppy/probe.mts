import assert from "node:assert/strict";
import { orderId, providerId, snapshot, store, worker } from "./fixture.mts";

const mode = process.argv[2];
const url = "https://carrier.example.invalid/track/R7";
function update(shipments) {
  worker.syncProvider(orderId, {id: providerId, status: {stage: "InProgress"}, shipments});
}

try {
  if (mode === "counts" || mode === "reordered") {
    const parcels = [
      {id: "parcel-A", status: "Shipped", tracking: {number: "R7"}},
      {id: "parcel-B", status: "Shipped"},
    ];
    update(parcels);
    await worker.tick();
    update(mode === "reordered" ? [...parcels].reverse() : parcels);
    await worker.tick();
    const state = snapshot();
    console.log(JSON.stringify(state));
    assert.equal(state.status, "shipped");
    assert.equal(state.jobs.length, 2, "one queued notification per newly dispatched parcel");
    assert.ok(state.jobs.every(job => job.state === "done"));
    assert.deepEqual(state.messages, ["This shipment has no tracking number available.", "Tracking: R7"]);
  } else {
    assert.ok(["absent", "empty", "updated"].includes(mode));
    update([{id: "parcel-A", status: "Shipped", tracking: {number: "R7", url}}]);
    await worker.tick();
    const first = snapshot();
    assert.deepEqual(first.messages, ["Tracking: R7 — " + url]);
    const later = mode === "updated"
      ? {id: "parcel-A", status: "Shipped", tracking: {number: "R8", url: url.replace("R7", "R8")}}
      : {id: "parcel-A", status: "Processing", ...(mode === "empty" ? {tracking: {}} : {})};
    update([later]);
    update([later]);
    await worker.tick();
    const after = snapshot();
    console.log(JSON.stringify({mode, first, after}));
    assert.equal(after.status, "shipped");
    if (mode === "updated") {
      assert.deepEqual(after.shipments[0].tracking, later.tracking);
      assert.deepEqual(after.messages, [...first.messages, "Tracking: R8 — " + later.tracking.url]);
    } else {
      assert.deepEqual(after.shipments[0].tracking, {number: "R7", url}, "an incomplete update must preserve available tracking");
      assert.deepEqual(after.messages, first.messages, "an incomplete update must not issue an untracked dispatch notice");
    }
  }
} finally {
  store.db.close();
}
