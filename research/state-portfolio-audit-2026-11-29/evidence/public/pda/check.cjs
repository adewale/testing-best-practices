const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const os = require("node:os");
const { DatabaseSync } = require("node:sqlite");
const { JSDOM } = require("jsdom");
const esbuild = require("esbuild");

const source = path.resolve(process.argv[2]);
const dom = new JSDOM('<html><body><div id="root"></div></body></html>', { url: "https://pda.example/" });
global.window = dom.window;
global.document = dom.window.document;
Object.defineProperty(global, "navigator", { value: dom.window.navigator, configurable: true });
global.IS_REACT_ACT_ENVIRONMENT = true;
const React = require("react");
const { createRoot } = require("react-dom/client");

function sqlStorage() {
  const db = new DatabaseSync(":memory:");
  return { exec(statement, ...bindings) {
    const result = db.prepare(statement).all(...bindings);
    return { toArray: () => result };
  } };
}

async function product() {
  const temporary = fs.mkdtempSync(path.join(os.tmpdir(), "pda-audit-bundle-"));
  const output = path.join(temporary, "production.cjs");
  const buildResult = await esbuild.build({
    absWorkingDir: source,
    stdin: {
      contents: [
        'export { NotificationSettings } from "./src/ui/notifications.tsx"',
        'export { PushSubscriptions, MAX_PUSH_SUBSCRIPTIONS, parseSubscription } from "./src/web-push.ts"',
        'export { Scheduler } from "./src/schedules.ts"',
        'export { migrate } from "./src/poppy/store.ts"',
        'export { writeCard } from "./src/poppy/cards.ts"'
      ].join("\n"),
      resolveDir: source,
      loader: "ts"
    },
    outfile: output, format: "cjs", jsx: "automatic", platform: "node", metafile: true, tsconfigRaw: {},
    bundle: true, external: ["react", "react/*", "jose"],
    plugins: [{ name: "test-adapters", setup(build) {
      build.onResolve({ filter: /^(@cloudflare\/kumo|agents\/lifecycle)$/ }, args => ({ path: args.path, namespace: "adapter" }));
      build.onLoad({ filter: /.*/, namespace: "adapter" }, args => ({
        contents: args.path === "@cloudflare/kumo"
          ? 'export const cn = (...xs) => xs.filter(Boolean).join(" "); export const Button=null, LinkButton=null, Tooltip=null;'
          : 'export class LifecycleCapability { constructor() { const m = new Map; this.lifecycle={jobs:{get:id=>m.get(id),push:async j=>m.set(j.id,j),cancel:async id=>m.delete(id)}}; } }'
      }));
    }}]
  });
  if (process.argv[3]) {
    const inputs = Object.keys(buildResult.metafile.inputs).filter(input => input.startsWith("src/")).sort();
    fs.writeFileSync(process.argv[3], JSON.stringify(inputs, null, 2) + "\n");
  }
  try { return require(output); } finally { fs.rmSync(temporary, { recursive: true, force: true }); }
}

function fixture(endpoint) {
  const publicPoint = Buffer.alloc(65, 1);
  publicPoint[0] = 4;
  return { endpoint, keys: { p256dh: publicPoint.toString("base64url"), auth: Buffer.alloc(16, 1).toString("base64url") } };
}

async function deviceCase(p, loseRequest) {
  const store = new p.PushSubscriptions(sqlStorage());
  const endpoint = "https://fcm.googleapis.com/fcm/send/local-first";
  const raw = fixture(endpoint);
  const posts = [];
  let serial = 0;
  let current = null;
  const register = rawValue => {
    const value = p.parseSubscription(rawValue);
    assert.equal(typeof value, "object");
    store.add(value, ++serial);
  };
  const registration = { pushManager: {
    getSubscription: async () => current,
    subscribe: async () => current = { endpoint, toJSON: () => raw, unsubscribe: async () => { current = null; return true; } }
  } };
  Object.defineProperty(navigator, "serviceWorker", { configurable: true, value: {
    getRegistration: async () => registration, register: async () => registration, ready: Promise.resolve(registration)
  } });
  window.PushManager = class {};
  global.Notification = window.Notification = { permission: "granted", requestPermission: async () => "granted" };
  global.fetch = async (url, init) => {
    if (url === "/api/push/key") return Response.json({ publicKey: raw.keys.p256dh });
    assert.equal(url, "/api/push/subscription");
    assert.equal(init.method, "POST");
    posts.push(url);
    if (loseRequest) throw new TypeError("simulated offline request");
    register(JSON.parse(init.body));
    return new Response(null, { status: 201 });
  };
  const mount = async () => {
    const root = createRoot(document.getElementById("root"));
    await React.act(async () => root.render(React.createElement(p.NotificationSettings)));
    return root;
  };
  const toggle = () => document.querySelector('[role="switch"]');
  let root = await mount();
  assert.equal(toggle().checked, false);
  await React.act(async () => toggle().click());
  assert.equal(toggle().checked, !loseRequest);
  if (loseRequest) {
    assert.match(document.querySelector('[role="alert"]').textContent, /couldn't be turned on/);
  } else {
    assert.equal(store.all().some(s => s.endpoint === endpoint), true);
    for (let i = 0; i < p.MAX_PUSH_SUBSCRIPTIONS; i++) register(fixture("https://fcm.googleapis.com/fcm/send/local-" + i));
  }
  assert.ok(current);
  assert.equal(store.all().some(s => s.endpoint === endpoint), false);
  await React.act(async () => root.unmount());
  root = await mount();
  assert.equal(toggle().checked, true);
  assert.equal(posts.length, 1);
  console.log(JSON.stringify({ test: loseRequest ? "registration interrupted" : "oldest device evicted",
    browserSubscribed: !!current, agentHasThisDevice: false, agentDeviceCount: store.count(), switchCheckedAfterRemount: toggle().checked }));
  await React.act(async () => root.unmount());
}

async function taskCase(p, failCard) {
  const storage = { sql: sqlStorage() };
  let now = Date.UTC(2026, 10, 29, 11, 0);
  let starts = 0, cardAttempts = 0, cards = 0, pushes = 0;
  p.migrate(storage.sql);
  if (failCard) storage.sql.exec("CREATE TRIGGER fail_first_card BEFORE INSERT ON poppy_cards BEGIN SELECT RAISE(FAIL, 'simulated card write failure'); END");
  const completion = Promise.withResolvers();
  const options = {
    storage, now: () => now, jobTime: x => x, maySignIn: () => true,
    startTask: async () => { starts++; return { ok: true }; }, taskEnded: () => completion.promise,
    showCard: async card => {
      cardAttempts++;
      try { p.writeCard(storage.sql, card, now); }
      finally { if (failCard && cardAttempts === 1) storage.sql.exec("DROP TRIGGER fail_first_card"); }
    },
    push: async () => { pushes++; }, changed: () => {},
    units: { job: async (_fields, fn) => fn({ set() {}, fail() {} }) }
  };
  const scheduler = new p.Scheduler(options);
  const { schedule } = await scheduler.create({ kind: "task", text: "Check a delivery", when: { in: "PT1H" }, timeZone: "UTC", createdFrom: "local-task-tool" });
  now = schedule.nextRun;
  const op = "schedule:" + schedule.id + ":" + now;
  const job = scheduler.lifecycle.jobs.get("schedule:" + schedule.id);
  await scheduler.onJob({ job });
  assert.equal(scheduler.store.run(op).outcome, "started");
  assert.equal(scheduler.store.get(schedule.id).status, "done");
  completion.resolve({ status: "done" });
  await scheduler.settledForTests();
  const reloaded = new p.Scheduler(options);
  await reloaded.onStart();
  await reloaded.settledForTests();
  cards = storage.sql.exec("SELECT count(*) AS n FROM poppy_cards").toArray()[0].n;
  const outcome = reloaded.store.run(op).outcome;
  assert.equal(outcome, "done");
  assert.equal(cardAttempts, 1);
  assert.equal(cards, failCard ? 0 : 1);
  assert.equal(pushes, failCard ? 0 : 1);
  assert.equal(starts, 1);
  assert.equal(reloaded.store.started().length, 0);
  console.log(JSON.stringify({ test: failCard ? "completion card failed once" : "successful control", outcome,
    starts, cardAttempts, cards, pushes, unsettledAfterStartup: reloaded.store.started().length }));
}

(async () => {
  const p = await product();
  await deviceCase(p, true);
  await deviceCase(p, false);
  await taskCase(p, false);
  await taskCase(p, true);
})().catch(error => { console.error(error); process.exitCode = 1; });
