import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { resolve } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { pathToFileURL } from 'node:url';

const [source, selection = 'all'] = process.argv.slice(2);
if (!source || !['all', 'controls', 'witnesses'].includes(selection)) {
  throw new Error('Usage: node replay.mjs PINNED_SOURCE [all|controls|witnesses]');
}
const root = pathToFileURL(resolve(source) + '/');
const entry = new URL('src/index.ts', root).href;
registerHooks({
  resolve(specifier, context, next) {
    if (context.parentURL === entry && specifier === './app') {
      return { url: 'data:text/javascript,export default { fetch() { throw Error("HTTP adapter was called") } }', shortCircuit: true };
    }
    if (context.parentURL?.startsWith(root.href) && /^\.\/\w+$/.test(specifier)) {
      return { url: new URL(specifier + '.ts', context.parentURL).href, shortCircuit: true };
    }
    return next(specifier, context);
  },
});
const { runDiscovery } = await import(new URL('src/scanner.ts', root));
const { default: worker } = await import(entry);

function database() {
  const sqlite = new DatabaseSync(':memory:');
  for (const file of ['0001_initial.sql', '0002_inbox_indexes.sql', '0003_remove_action_item_priority.sql']) {
    sqlite.exec(readFileSync(new URL('migrations/' + file, root), 'utf8'));
  }
  const DB = {
    prepare(sql) {
      const stmt = sqlite.prepare(sql);
      let args = [];
      return {
        bind(...values) { args = values; return this; },
        async run() { stmt.run(...args); return { success: true }; },
        async all() { return { results: stmt.all(...args), success: true }; },
        async first() { return stmt.get(...args) ?? null; },
      };
    },
  };
  return { sqlite, DB };
}

const firstTime = '2026-07-01T08:00:00Z';
const laterTime = '2026-07-02T08:00:00Z';
function mention(number, updated_at) {
  return {
    id: String(number), reason: 'mention', updated_at, unread: true,
    subject: { type: 'Issue', title: `Mention ${number}`, url: `https://api.github.com/repos/example/notes/issues/${number}` },
    repository: { full_name: 'example/notes', html_url: 'https://github.com/example/notes' },
  };
}
const invite = {
  id: 17, created_at: firstTime,
  url: 'https://api.github.com/user/repository_invitations/17',
  html_url: 'https://github.com/example/project/invitations',
  repository: { full_name: 'example/project', html_url: 'https://github.com/example/project' },
};
const emptyCollections = new Set(['/user/memberships/orgs', '/user/repos']);

async function scan(env, sqlite, provider) {
  const sent = [];
  const interactions = [];
  const unexpected = [];
  env.GITHUB_QUEUE = { async sendBatch(batch) { sent.push(...batch.map(message => message.body)); } };
  globalThis.fetch = async (url, init) => {
    const { pathname } = new URL(url);
    if (pathname === '/notifications') return Response.json(provider.mentions);
    if (pathname === '/user/repository_invitations') {
      const validator = new Headers(init.headers).get('If-None-Match');
      const unchanged = Boolean(provider.etag) && validator === provider.etag;
      const response = unchanged ? new Response(null, { status: 304 }) : Response.json(provider.invitations, {
        headers: provider.etag ? { etag: provider.etag } : {},
      });
      interactions.push({ validator, status: response.status });
      return response;
    }
    if (pathname === '/search/issues') return Response.json({ total_count: 0, items: [] });
    if (emptyCollections.has(pathname)) return Response.json([]);
    if (pathname === '/rate_limit') return Response.json({ resources: { core: { remaining: 100 } } });
    unexpected.push(pathname);
    throw new Error(`Unexpected request ${pathname}`);
  };
  const discovery = await runDiscovery(env, 'manual', 'local-fixture-token');
  assert.deepEqual(unexpected, []);
  assert.equal(interactions.length, 1);
  const runId = discovery.runId;
  const byId = sqlite.prepare('SELECT id FROM github_changes WHERE id = ?');
  const missingIds = sent.filter(message => !byId.get(message.changeId)).map(message => message.changeId);
  const receipt = { ack: 0, retry: 0 };
  await worker.queue({ messages: sent.map(body => ({ body, ack() { receipt.ack++; }, retry() { receipt.retry++; } })) }, env);
  const run = sqlite.prepare('SELECT status, candidate_count, processed_count FROM scan_runs WHERE id = ?').get(runId);
  const rows = sqlite.prepare('SELECT canonical_subject_key, id, processing_status FROM github_changes WHERE run_id = ? ORDER BY canonical_subject_key').all(runId);
  const inbox = sqlite.prepare('SELECT title FROM action_items WHERE ignored_at IS NULL ORDER BY title').all().map(row => row.title);
  const summary = JSON.parse(sqlite.prepare("SELECT value FROM settings WHERE key = 'last_refresh_summary'").get().value);
  return { request: interactions[0], receipt, missingIds, rows, inbox, resolved: summary.resolvedCount, run };
}

async function etagCase(name, second) {
  const { sqlite, DB } = database();
  const env = { DB, OWNER_LOGIN: 'owner' };
  const initial = await scan(env, sqlite, { mentions: [], invitations: [invite], etag: '"invite-1"' });
  const title = 'Repository invitation: example/project';
  assert.deepEqual(initial.inbox, [title]);
  assert.equal(initial.run.processed_count, 1);
  const next = await scan(env, sqlite, second);
  sqlite.close();
  const expectedPresence = second.invitations.some(item => item.id === invite.id);
  const actualPresence = next.inbox.includes(title);
  const expectedResolved = expectedPresence ? 0 : 1;
  const expectedStatus = expectedPresence ? 304 : 200;
  assert.deepEqual(next.request, { validator: '"invite-1"', status: expectedStatus });
  assert.deepEqual(next.receipt, { ack: second.mentions.length, retry: 0 });
  return { name, initialInbox: initial.inbox, secondInvitationRequest: next.request, expectedPresence, actualPresence,
    expectedResolved, actualResolved: next.resolved, finalInbox: next.inbox, finalScanStatus: next.run.status,
    pass: actualPresence === expectedPresence && next.resolved === expectedResolved };
}

async function queueCase(name, secondATime) {
  const { sqlite, DB } = database();
  const env = { DB, OWNER_LOGIN: 'owner' };
  const first = await scan(env, sqlite, { mentions: [mention(1, firstTime)], invitations: [] });
  assert.deepEqual(first.receipt, { ack: 1, retry: 0 });
  assert.equal(first.run.processed_count, 1);
  const second = await scan(env, sqlite, { mentions: [mention(1, secondATime), mention(2, laterTime)], invitations: [] });
  sqlite.close();
  assert.equal(second.run.candidate_count, 2);
  assert.deepEqual(second.receipt, { ack: 2, retry: 0 });
  const pending = second.rows.filter(row => row.processing_status === 'pending');
  return { name, repeatTime: secondATime, firstStoredA: first.rows[0].id, candidateCount: second.run.candidate_count,
    processedCount: second.run.processed_count, queue: second.receipt, queuedIdsAbsentFromStorage: second.missingIds,
    pending, finalScanStatus: second.run.status, expectedProcessed: 2,
    pass: !second.missingIds.length && !pending.length && second.run.processed_count === 2 };
}

const results = [];
if (selection !== 'witnesses') {
  results.push(await etagCase('unchanged invitation and idle inbox', { invitations: [invite], etag: '"invite-1"', mentions: [] }));
  results.push(await etagCase('withdrawn invitation and new mention', { invitations: [], etag: '"invite-2"', mentions: [mention(2, laterTime)] }));
  results.push(await queueCase('both notifications carry new versions', laterTime));
}
if (selection !== 'controls') {
  results.push(await etagCase('unchanged invitation and new mention', { invitations: [invite], etag: '"invite-1"', mentions: [mention(2, laterTime)] }));
  results.push(await queueCase('one repeat and one new notification', firstTime));
}
console.log(JSON.stringify(results, null, 2));
process.exitCode = results.every(result => result.pass) ? 0 : 1;
