import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { resolve } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [scenario, mode, checkout] = process.argv.slice(2);
const source = checkout ?? fileURLToPath(new URL('../../../sources/sunrise/', import.meta.url));
const scanner = pathToFileURL(resolve(source, 'src/scanner.ts')).href;

// Node resolves the two extensionless imports the project's TS bundler accepts.
registerHooks({
  resolve(specifier, context, next) {
    if (context.parentURL === scanner && ['./classifier', './db'].includes(specifier)) {
      return next(specifier + '.ts', context);
    }
    return next(specifier, context);
  },
});
const { runDiscovery, processGithubChange } = await import(scanner);

const db = new DatabaseSync(':memory:');
for (const name of ['0001_initial.sql', '0002_inbox_indexes.sql', '0003_remove_action_item_priority.sql']) {
  db.exec(readFileSync(resolve(source, 'migrations', name), 'utf8'));
}

// Preserve every production SQL statement. These methods translate D1's
// result shape to and from the real SQLite binding.
function prepared(statement, args = []) {
  return {
    bind: (...nextArgs) => prepared(statement, nextArgs),
    first: async () => statement.get(...args) ?? null,
    all: async () => ({ results: statement.all(...args) }),
    run: async () => statement.run(...args),
  };
}
const messages = [];
const env = {
  OWNER_LOGIN: 'owner',
  DB: { prepare: (sql) => prepared(db.prepare(sql)) },
  GITHUB_QUEUE: { async sendBatch(batch) { messages.push(...batch.map(({ body }) => body)); } },
};

function notification(id, title, date = '2026-05-10T12:00:00Z', reason = 'mention') {
  return {
    id: String(id), reason, updated_at: date, unread: true,
    subject: { title, type: 'Issue', url: 'https://api.github.com/repos/example/repo/issues/' + id },
    repository: { full_name: 'example/repo', html_url: 'https://github.com/example/repo' },
  };
}

// Route all network calls in this process to fixtures. No external requests.
function github(getNotifications) {
  globalThis.fetch = async (input, options) => {
    const url = new URL(input);
    assert.equal(url.host, 'api.github.com');
    if (url.pathname === '/notifications') return getNotifications(url, new Headers(options?.headers));
    if (url.pathname === '/search/issues') return Response.json({ total_count: 0, incomplete_results: false, items: [] });
    if (url.pathname === '/rate_limit') return Response.json({ resources: { core: { remaining: 500, reset: 1800000000 } } });
    if (['/user/repository_invitations', '/user/memberships/orgs', '/user/repos'].includes(url.pathname)) return Response.json([]);
    throw new Error('Unexpected fixture path ' + url.pathname);
  };
}
const refresh = () => runDiscovery(env, 'manual', 'fixture-token');
async function deliver(queued) {
  for (const body of queued) await processGithubChange(env, body);
}

async function queueOwnership() {
  assert.ok(['timely', 'delayed'].includes(mode));
  const shared = notification(1, 'First subject');
  let notifications = [shared];
  github(() => Response.json(notifications));

  const a = await refresh();
  const firstBatch = messages.splice(0);
  assert.equal(firstBatch.length, 1);
  const [aShared] = firstBatch;
  assert.equal(aShared.runId, a.runId);
  if (mode === 'timely') await deliver([aShared]);
  notifications = [shared, notification(2, 'Second subject')];
  const b = await refresh();
  const batch = messages.splice(0);
  assert.equal(batch.length, 2);
  const [bShared, bOther] = batch;
  assert.equal(bShared.changeId, aShared.changeId);
  assert.notEqual(bOther.changeId, aShared.changeId);
  assert.equal(bShared.runId, b.runId);
  assert.equal(bOther.runId, b.runId);

  if (mode === 'delayed') await deliver([aShared]);
  await deliver([bShared]);
  function counts(run) {
    const row = db.prepare('SELECT processed_count, candidate_count FROM scan_runs WHERE id = ?').get(run.runId);
    return [row.processed_count, row.candidate_count];
  }
  const beforeOther = { a: counts(a), b: counts(b), pending: db.prepare("SELECT count(*) AS n FROM github_changes WHERE processing_status = 'pending'").get().n };
  await deliver([bOther]);
  const final = { a: counts(a), b: counts(b) };
  console.log(JSON.stringify({ scenario, mode, countsAs: '[processed,candidates]', beforeOther, final }));
  assert.deepEqual(final, { a: [1, 1], b: [2, 2] }, 'Each origin run must receive credit once per delivered candidate');
}

async function cachedPagination() {
  assert.ok(['full', 'mixed'].includes(mode));
  let round = 0;
  const requests = [];
  // Both scenarios have 100 notification threads on page one. Subscribed
  // filler is legitimately filtered by the application's default setting.
  const filler = Array.from({ length: 99 }, (_, i) => notification(i + 10, 'Watched issue', '2026-05-09T12:00:00Z', 'subscribed'));
  github((url, headers) => {
    const page = Number(url.searchParams.get('page') ?? 1);
    const tag = page === 1 ? (round === 1 ? '"first-v1"' : '"first-v2"') : '"second-v1"';
    const advertisesTag = page === 1 || mode === 'mixed';
    const cached = advertisesTag && headers.get('if-none-match') === tag;
    requests.push([round, page, cached ? 304 : 200]);
    const responseHeaders = {};
    if (advertisesTag) responseHeaders.etag = tag;
    if (page === 1) {
      url.searchParams.set('page', '2');
      responseHeaders.link = '<' + url.href + '>; rel="next"';
    }
    if (cached) return new Response(null, { status: 304, headers: responseHeaders });
    if (page === 2) return Response.json([notification(200, 'Last page', '2026-05-08T12:00:00Z')], { headers: responseHeaders });
    const target = round === 1
      ? notification(1, 'Original title')
      : notification(1, 'Updated title', '2026-05-11T12:00:00Z');
    return Response.json([target, ...filler], { headers: responseHeaders });
  });
  const snapshots = [];
  for (round = 1; round <= 3; round++) {
    const run = await refresh();
    await deliver(messages.splice(0));
    const item = db.prepare("SELECT title, updated_at FROM action_items WHERE canonical_subject_key = 'github:example/repo/issues/1'").get();
    snapshots.push({ found: run.candidateCount, title: item.title, updated: item.updated_at });
  }
  console.log(JSON.stringify({ scenario, mode, requestsAs: '[round,page,status]', requests, snapshots }));
  assert.deepEqual(snapshots.map(({ title }) => title), ['Original title', 'Updated title', 'Updated title'], 'A changed notification from a successful first page must reach the inbox');
}

try {
  if (scenario === 'queue') await queueOwnership();
  else if (scenario === 'pages') await cachedPagination();
  else throw new Error('Expected queue timely|delayed or pages full|mixed, optionally followed by a source checkout path');
} finally {
  db.close();
}
