import assert from "node:assert/strict";

globalThis.fetch = () => { throw new Error("Fixture unexpectedly attempted a network request"); };
export const store = await import("./server/store.js");
export const worker = await import("./server/worker.js");
const {orderView} = await import("./server/commerce.js");
export const orderId = "order-fixture";
export const providerId = "printer-fixture";
const now = Date.now();
const quote = {
  owner: "session", id: "quote-fixture", orderingMethod: "visual-demo",
  email: "buyer@example.invalid", product: "prints",
  address: { name: "Buyer", line1: "100 Example Rd", city: "Example", state: "CA", postalCode: "94016", country: "US" },
  items: [{photoId: "photo-fixture", quantity: 1, fit: "cover"}],
  previews: [], estimate: "7–12 business days", shippingMethod: "Budget", finish: "lustre",
  summary: "One print", subtotal: 1200, shipping: 0, tax: 0, total: 1200, currency: "USD",
  created: now, expires: now + 900000,
};
store.put("order", orderId, {
  id: orderId, owner: "session", operationId: "op-fixture", quote, created: now,
  status: "submitted", viewToken: "local", paidAt: now, prodigiId: providerId, shipments: [],
}, "session");

export function snapshot() {
  const order = store.requireRecord("order", orderId);
  const jobs = store.db.prepare("SELECT id, state FROM jobs WHERE kind=? AND record_id=? ORDER BY id")
    .all("email-shipment", orderId);
  const messages = store.all("email", orderId);
  assert.ok(messages.every(mail => mail.sent && mail.delivery === "captured"));
  return {
    status: order.status,
    shipments: orderView(order).shipments.map(s => ({id: s.id, status: s.status, tracking: s.tracking})),
    jobs,
    messages: messages.map(mail => mail.text.match(/Tracking: [^\n]+|This shipment has no tracking number available\./)?.[0]).sort(),
  };
}
