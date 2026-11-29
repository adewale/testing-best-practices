const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const { stripTypeScriptTypes } = require('node:module');
const { setTimeout: delay } = require('node:timers/promises');

const sourceRoot = path.resolve(process.argv[2]);
const miniflarePath = process.argv[3] || 'miniflare';
const { Miniflare, NoOpLog } = require(miniflarePath);

async function buildWorker() {
  const relative = 'skills/cloudflare/references/do-storage/patterns.md';
  const reference = await fs.readFile(path.join(sourceRoot, relative), 'utf8');
  const block = reference.match(/## Batch Processing with Alarms\s+```typescript\n([\s\S]*?)\n```/);
  assert.ok(block, 'batch example exists in pinned Markdown');
  const example = stripTypeScriptTypes(block[1]);
  return `
    import { DurableObject } from 'cloudflare:workers';
    ${example}

    export class AuditBatch extends BatchProcessor {
      constructor(ctx, env) {
        super(ctx, env);
        this.sql = ctx.storage.sql;
        this.sql.exec('CREATE TABLE IF NOT EXISTS processed_items(item TEXT, timestamp INTEGER)');
      }
      async snapshot() {
        const processed = this.sql.exec('SELECT item FROM processed_items ORDER BY rowid').toArray();
        return { scheduled: (await this.ctx.storage.getAlarm()) !== null,
                 pending: [...this.pending], processed: processed.map(row => row.item) };
      }
      async alarm(...args) {
        const before = [...this.pending];
        let error;
        try { await super.alarm(...args); }
        catch (caught) { error = caught; }
        await this.env.EVENTS.fetch('http://events.local/', {
          method: 'POST', body: JSON.stringify({ before, error: error ? String(error) : null })
        });
        if (error) throw error;
      }
    }
    export default {
      async fetch(request, env) {
        const stub = env.BATCH.get(env.BATCH.idFromName('same-logical-object'));
        if (request.method === 'POST') await stub.addItem('book');
        return Response.json(await stub.snapshot());
      }
    };
  `;
}

function start(script, persist, events) {
  return new Miniflare({
    name: 'batch-example', modules: true, script, cf: false, log: new NoOpLog(),
    compatibilityDate: '2025-05-01', durableObjectsPersist: persist,
    durableObjects: { BATCH: { className: 'AuditBatch', useSQLite: true } },
    serviceBindings: {
      EVENTS: async (request) => {
        events.push(await request.json());
        return new Response(null, { status: 204 });
      }
    },
    outboundService: () => new Response(null, { status: 503 })
  });
}

async function observe(worker, method) {
  const result = await worker.dispatchFetch('http://worker.local/', { method });
  const body = await result.text();
  assert.equal(result.status, 200, body);
  return JSON.parse(body);
}

async function runCase(script, root, restart) {
  const events = [];
  const persist = path.join(root, restart ? 'restarted' : 'warm');
  let worker = start(script, persist, events);
  try {
    const accepted = await observe(worker, 'POST');
    assert.deepEqual(accepted, { scheduled: true, pending: ['book'], processed: [] });
    if (restart) {
      await worker.dispose();
      worker = start(script, persist, events);
    }
    const beforeDelivery = await observe(worker, 'GET');
    assert.deepEqual(beforeDelivery, {
      scheduled: true, pending: restart ? [] : ['book'], processed: []
    });
    const deadline = Date.now() + 15_000;
    while (!events.length && Date.now() < deadline) await delay(50);
    assert.ok(events.length, 'runtime must actually deliver alarm');
    const afterDelivery = await observe(worker, 'GET');
    const firstDelivery = events[0];
    assert.deepEqual(firstDelivery.before, restart ? [] : ['book']);
    if (restart) assert.match(firstDelivery.error, /incomplete input/i);
    else assert.equal(firstDelivery.error, null);
    assert.deepEqual(afterDelivery.processed, restart ? [] : ['book']);
    console.log(JSON.stringify({ restart, accepted, beforeDelivery, firstDelivery, afterDelivery }));
  } finally {
    await worker.dispose();
  }
}

async function main() {
  const script = await buildWorker();
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'skills-batch-'));
  try {
    await runCase(script, root, false);
    await runCase(script, root, true);
  } finally {
    await fs.rm(root, { recursive: true, force: true });
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
