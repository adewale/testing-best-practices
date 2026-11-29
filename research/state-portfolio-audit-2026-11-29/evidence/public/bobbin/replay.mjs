import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { dirname, resolve } from "node:path";
import { DatabaseSync } from "node:sqlite";
import { fileURLToPath } from "node:url";
import { SourceTextModule, SyntheticModule } from "node:vm";

const pinned = fileURLToPath(new URL("./pinned", import.meta.url));
const root = process.argv[2] || (existsSync(pinned) ? pinned : fileURLToPath(new URL("../../../sources/bobbin", import.meta.url)));
const manifest = JSON.parse(readFileSync(new URL("./pinned-blobs.json", import.meta.url)));
function read(file) {
  const raw = readFileSync(resolve(root, file));
  const blob = createHash("sha1").update(`blob ${raw.length}\0`).update(raw).digest("hex");
  assert.equal(blob, manifest.blobs[file], `Source digest differs from pinned Git blob: ${file}`);
  return raw.toString("utf8");
}

// Load these production modules unchanged apart from erasing TypeScript types.
// Register route callbacks in place of Hono. Any unexamined service throws if called.
const paths = [
  "src/routes/api.tsx", "src/jobs/queue-handler.ts", "src/jobs/ingest.ts",
  "src/lib/date.ts", "src/lib/db.ts", "src/lib/html.ts", "src/lib/slug.ts",
  "src/lib/text.ts", "src/db/artifacts.ts", "src/services/html-parser.ts",
  "src/data/source-registry.ts",
];
const source = new Map(paths.map((path) => [path, stripTypeScriptTypes(read(path))]));
const modules = new Map(paths.map((path) => [path, new SourceTextModule(source.get(path), { identifier: path })]));
class RouteTable {
  posts = new Map();
  get() {}
  post(path, handler) { this.posts.set(path, handler); }
}
function link(specifier, parent) {
  const name = resolve("/", dirname(parent.identifier), specifier).slice(1) + ".ts";
  if (modules.has(name)) return modules.get(name);
  const imports = [...source.get(parent.identifier).matchAll(/import\s*\{([^}]+)\}\s*from\s*"([^"]+)"/g)];
  const found = imports.find((match) => match[2] === specifier);
  assert.ok(found, `Unrecognized import form for ${specifier}`);
  const names = found[1].split(",").map((entry) => entry.trim().split(/\s+/)[0]).filter(Boolean);
  return new SyntheticModule(names, function () {
    for (const symbol of names) {
      let value = () => { throw new Error(`Unexercised dependency invoked: ${specifier}.${symbol}`); };
      if (symbol === "Hono") value = RouteTable;
      if (symbol === "normalizeTopicExtractorMode") value = (mode) => { assert.equal(mode, "naive"); return mode; };
      this.setExport(symbol, value);
    }
  });
}
for (const module of modules.values()) {
  if (module.status === "unlinked") await module.link(link);
  if (module.status === "linked") await module.evaluate();
}
const { apiRoutes } = modules.get("src/routes/api.tsx").namespace;
const { handleEnrichmentBatch, queueJobKey } = modules.get("src/jobs/queue-handler.ts").namespace;
const { CURRENT_ENRICHMENT_VERSION: version } = modules.get("src/jobs/ingest.ts").namespace;
const { KNOWN_SOURCES } = modules.get("src/data/source-registry.ts").namespace;
const docId = KNOWN_SOURCES[0].docId;

function fixture() {
  const sql = new DatabaseSync(":memory:");
  for (const file of [
    "0001_initial_schema", "0003_episode_format", "0017_source_fidelity_and_llm_ingest",
    "0018_large_artifact_chunks", "0019_chunk_footnotes", "0023_cost_controls_and_queue_state",
  ]) sql.exec(read(`migrations/${file}.sql`));
  // Provide the two chunk flags from intervening migrations in this focused fixture.
  sql.exec("ALTER TABLE chunks ADD COLUMN enriched INTEGER NOT NULL DEFAULT 0");
  sql.exec("ALTER TABLE chunks ADD COLUMN enrichment_version INTEGER NOT NULL DEFAULT 0");
  sql.prepare("INSERT INTO sources(id,google_doc_id,title) VALUES(1,?, 'Source')").run(docId);
  sql.exec("INSERT INTO episodes(id,source_id,slug,title,published_date,year,month,day) VALUES(1,1,'edition','Edition','2026-05-01',2026,5,1)");
  sql.exec("INSERT INTO chunks(id,episode_id,slug,title,content,content_plain,position) VALUES(7,1,'entry','Original','Original','Original',0)");
  const DB = {
    prepare(query) {
      function bound(...values) {
        return {
          bind: bound,
          first: () => sql.prepare(query).get(...values) ?? null,
          all: () => ({ results: sql.prepare(query).all(...values) }),
          run: () => sql.prepare(query).run(...values),
        };
      }
      return bound();
    },
    batch: (statements) => statements.map((statement) => statement.run()),
  };
  const sent = [];
  const env = {
    DB, ADMIN_SECRET: "fixture", TOPIC_EXTRACTOR_MODE: "naive",
    ENRICHMENT_QUEUE: { send: async (body) => sent.push(body) },
    __TEST_FETCH_GOOGLE_DOC: async () => ({
      html: '<h1 id="edition"><span>5/1/26</span></h1><ul><li style="margin-left:36pt"><span>Revised passage on paper recycling.</span></li></ul>',
      fetchedAt: "2026-05-02T09:00:00Z",
    }),
  };
  const post = (path, query = {}) => apiRoutes.posts.get(path)({
    env, req: { query: (key) => query[key], header: () => "Bearer fixture" },
    json: (body, status = 200) => { assert.equal(status, 200, JSON.stringify(body)); return body; },
  });
  return { sql, sent, env, post };
}

async function consume(env, body, id) {
  const calls = [];
  await handleEnrichmentBatch({ messages: [{
    id, body, attempts: 1, ack: () => calls.push("ack"), retry: () => calls.push("retry"),
  }] }, env);
  return calls;
}

async function backfillWitness() {
  const { sql, sent, env, post } = fixture();
  const body = { type: "enrich-batch", chunkIds: [7] };
  const key = queueJobKey(body);
  // Start at the legitimate committed result of yesterday's successful work.
  sql.prepare("UPDATE chunks SET enriched = 1, enrichment_version = ? WHERE id = 7").run(version);
  sql.prepare("INSERT INTO queue_message_state(job_key,message_id,message_type,status,attempts,completed_at) VALUES(?, 'original', ?, 'completed', 1, datetime('now'))").run(key, body.type);
  assert.deepEqual(await consume(env, body, "duplicate"), ["ack"]);
  const before = await post("/enrich-parallel");
  assert.equal(before.dispatched, 0);
  const backfilled = await post("/backfill-source", { doc: docId, llm: "0" });
  assert.equal(backfilled.chunksUpdated, 1);
  const dispatched = await post("/enrich-parallel");
  assert.equal(dispatched.dispatched, 1);
  assert.deepEqual(sent, [body]);
  const disposition = await consume(env, sent[0], "after-edit");
  const chunk = { ...sql.prepare("SELECT content_plain, enriched, enrichment_version FROM chunks WHERE id = 7").get() };
  const receipt = { ...sql.prepare("SELECT message_id, status FROM queue_message_state WHERE job_key = ?").get(key) };
  const next = await post("/enrich-parallel");
  assert.deepEqual(disposition, ["ack"]);
  assert.deepEqual(chunk, { content_plain: "Revised passage on paper recycling.", enriched: 0, enrichment_version: 0 });
  assert.deepEqual(receipt, { message_id: "original", status: "completed" });
  assert.equal(next.dispatched, 1);
  console.log(JSON.stringify({ scenario: "edited chunk", initialDispatch: before.dispatched, backfilled: backfilled.chunksUpdated,
    dispatched: dispatched.dispatched, disposition, chunk, receipt, nextDispatch: next.dispatched }));
  sql.close();
}

async function deadLetterWitness(rejectSend) {
  const { sql, sent, env, post } = fixture();
  assert.equal((await post("/enrich-parallel")).dispatched, 1);
  // Simulate a producer/consumer schema mismatch after a valid dispatch.
  sql.exec("ALTER TABLE chunks RENAME COLUMN content_plain TO unavailable_plain");
  const events = [];
  const received = [];
  env.ENRICHMENT_DLQ = { async send(body) {
    assert.deepEqual(body, sent[0]);
    if (rejectSend) { events.push("DLQ rejected"); throw new Error("Service unavailable"); }
    received.push(structuredClone(body));
    events.push("DLQ accepted");
  } };
  const disposition = await consume(env, sent[0], "work");
  const job = { ...sql.prepare("SELECT status, last_error FROM queue_message_state").get() };
  assert.equal(job.status, "failed");
  assert.match(job.last_error, /no such column: content_plain/);
  assert.deepEqual(events, [rejectSend ? "DLQ rejected" : "DLQ accepted"]);
  assert.deepEqual(received, rejectSend ? [] : [sent[0]]);
  assert.deepEqual(disposition, ["ack"]);
  console.log(JSON.stringify({ scenario: rejectSend ? "rejected handoff" : "accepted handoff", events, received, disposition, job }));
  sql.close();
}

await backfillWitness();
await deadLetterWitness(false);
await deadLetterWitness(true);
