// Node 24: node --experimental-transform-types checkout-deadlines.mjs SOURCE CASE
// CASE is control, late-link, or terminal-retry. Each invocation owns a fresh DB.
import assert from "node:assert/strict";
import { mkdtemp, rm } from "node:fs/promises";
import { registerHooks } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { mock } from "node:test";
import { pathToFileURL } from "node:url";

const scenario = process.argv[3];
const minutes = { control: 5, "late-link": 61, "terminal-retry": 24 * 60 + 1 };
assert.ok(Object.hasOwn(minutes, scenario), "Specify control, late-link, or terminal-retry");
const source = pathToFileURL(path.resolve(process.argv[2]) + "/");
const productDirectories = ["server/", "src/"].map((directory) => new URL(directory, source).href);
const moduleBase = process.env.POPPY_AUDIT_MODULE_BASE || process.argv[2];
const packageParent = pathToFileURL(path.resolve(moduleBase, "resolve.mjs")).href;
const dependencies = new Set(["better-sqlite3", "jose", "sharp", "stripe", "zod"]);
registerHooks({
  resolve(specifier, context, next) {
    const productImport = productDirectories.some((prefix) => context.parentURL?.startsWith(prefix));
    if (productImport && specifier === "dotenv/config") {
      // The fixture supplies the entire application configuration below.
      return { url: "data:text/javascript,export%20%7B%7D", shortCircuit: true };
    }
    if (productImport && specifier.startsWith(".") && specifier.endsWith(".js")) {
      return next(specifier.slice(0, -3) + ".ts", context);
    }
    if ((productImport || context.parentURL === import.meta.url) && dependencies.has(specifier)) {
      return next(specifier, { ...context, parentURL: packageParent });
    }
    return next(specifier, context);
  },
});

const temp = await mkdtemp(path.join(tmpdir(), "poppy-checkout-deadline-"));
const product = (name) => import(new URL("server/" + name + ".ts", source));
let database;
try {
  Object.assign(process.env, {
    APP_MODE: "demo", DATA_DIR: temp, PUBLIC_URL: "http://127.0.0.1:5173",
    APP_SECRET: "local-checkout-fixture", AGENT_SANDBOX: "false",
    ALLOW_COMPAT_AGENT_SESSIONS: "false", SANDBOX_EMAIL_DELIVERY: "false",
    STRIPE_SECRET_KEY: "", PRODIGI_API_KEY: "", RESEND_API_KEY: "",
  });
  globalThis.fetch = () => { throw new Error("Unexpected external request"); };
  mock.timers.enable({ apis: ["Date"], now: Date.UTC(2026, 0, 15, 12) });
  const store = await product("store");
  database = store.db;
  const { propose, confirm, readOperation } = await product("commerce");
  const { tick } = await product("worker");
  const { registerRoutes } = await product("routes");
  const { upload } = await product("photos");
  const { default: sharp } = await import("sharp");

  // Retain the actual route callbacks. No HTTP listener, middleware, or browser.
  const routes = new Map();
  const capture = (method) => (route, ...handlers) => routes.set(method + " " + route, handlers.at(-1));
  const app = { get: capture("GET"), post: capture("POST"), use() {} };
  const pass = (_req, _res, next) => next();
  await registerRoutes(app, pass, pass, pass);
  function call(route, req) {
    let response;
    routes.get(route)(req, { json(body) { response = body; }, set() {} });
    return response;
  }

  const sessionInfo = call("POST /api/demo/session", {});
  const session = store.requireRecord("session", sessionInfo.token);
  const image = await sharp({ create: { width: 450, height: 300, channels: 3, background: "#999" } }).png().toBuffer();
  const photo = await upload(image, "fixture.png", session.id);
  const proposal = await propose({
    product: "prints", items: [{ photoId: photo.id, quantity: 1, fit: "cover" }],
    email: "fixture@example.invalid",
    address: { name: "Fixture", line1: "1 Example St", city: "Example", state: "CA", postalCode: "94016", country: "US" },
  }, session, "deadline-fixture-001");
  const accepted = confirm(proposal.operation_id, session.id, proposal.revision, "user");
  const order = store.requireRecord("order", accepted.orderId);
  const job = () => database.prepare(
    "SELECT state, attempts, next_at, error FROM jobs WHERE record_id=? AND kind='checkout'"
  ).get(order.id);
  const request = { params: { id: order.id }, get: (header) => header === "X-Order-Token" ? order.viewToken : undefined };
  assert.equal(accepted.state, "in_progress");
  assert.equal(job().state, "pending");

  const delay = minutes[scenario];
  mock.timers.tick(delay * 60000);
  await tick();
  function observe() {
    const operation = readOperation(proposal.operation_id, session.id);
    const stored = store.requireRecord("order", order.id);
    const view = call("GET /api/order-view/:id", request);
    const work = job();
    return {
      operation: operation.state, resultHasCheckoutLink: Boolean(operation.result?.data?.checkout_url),
      order: view.status, viewHasCheckoutLink: Boolean(view.checkoutUrl), viewSaysExpired: view.checkoutExpired,
      paymentRecorded: Boolean(view.paidAt),
      secondsLeft: stored.checkoutExpires === undefined ? null : stored.checkoutExpires - Date.now() / 1000,
      job: work.state, attempts: work.attempts, error: work.error,
    };
  }
  const firstRead = observe();
  const result = { scenario, firstDeliveryAfterMinutes: delay, firstRead };
  if (scenario === "terminal-retry") {
    if (job().state === "pending") {
      mock.timers.setTime(job().next_at + 1);
      await tick();
    }
    result.nextDueRead = observe();
  } else if (firstRead.resultHasCheckoutLink) {
    try {
      result.pay = call("POST /api/demo/pay/:id", request);
    } catch (error) {
      if (!error.code || !error.status) throw error;
      result.pay = { httpStatus: error.status, code: error.code };
    }
    result.recordedPayment = Boolean(store.requireRecord("order", order.id).paidAt);
    // A successful demo payment kicks its local worker without awaiting it.
    await new Promise((resolve) => setImmediate(resolve));
    await tick();
  }
  console.log(JSON.stringify(result, null, 2));
  if (scenario === "control") {
    assert.equal(firstRead.operation, "succeeded");
    assert.equal(firstRead.job, "done");
    assert.equal(firstRead.viewSaysExpired, false);
    assert.deepEqual(result.pay, { ok: true });
    assert.equal(result.recordedPayment, true);
  } else if (scenario === "late-link") {
    assert.ok(
      !firstRead.resultHasCheckoutLink || (result.pay?.ok && result.recordedPayment),
      "The newly published checkout link must allow immediate simulated payment",
    );
  } else {
    assert.ok(
      firstRead.operation !== "failed" ||
        (firstRead.job !== "pending" && result.nextDueRead.attempts === firstRead.attempts),
      "The worker must stop retrying a checkout it permanently refuses to prepare",
    );
  }
} finally {
  database?.close();
  mock.timers.reset();
  await rm(temp, { recursive: true, force: true });
}
