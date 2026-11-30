import { env, createExecutionContext, createMessageBatch, getQueueResult, SELF } from 'cloudflare:test';
import { afterEach, expect, it, vi } from 'vitest';
import worker from '../src/index';
import { runDiscovery } from '../src/scanner';
import type { QueueMessage } from '../src/types';

afterEach(() => { vi.unstubAllGlobals(); vi.restoreAllMocks(); });

const timestamp = '2026-05-01T10:00:00Z';
const secondTimestamp = '2026-05-02T10:00:00Z';
const api = 'https://api.github.com/repos/o/r';

function fixtureFetch(search: () => unknown[] = () => [], notifications: unknown[] = []) {
  vi.stubGlobal('fetch', async (target: string) => {
    const url = new URL(String(target));
    if (url.pathname === '/notifications') return Response.json(notifications);
    if (url.pathname === '/rate_limit') return Response.json({ resources: { core: { remaining: 500, reset: 1770000000 } } });
    if (url.pathname === '/search/issues') {
      const items = url.searchParams.get('q')?.includes('review-requested:ade') ? search() : [];
      return Response.json({ incomplete_results: false, total_count: items.length, items });
    }
    return Response.json([]);
  });
}

async function count(sql: string) {
  return (await env.DB.prepare(sql).first<{ n: number }>())!.n;
}

async function deliver(body: QueueMessage, id: string, attempts: number) {
  const batch = createMessageBatch<QueueMessage>('sunrise-github', [{ body, id, attempts, timestamp: new Date(timestamp) }]);
  await worker.queue(batch, env);
  const result = await getQueueResult(batch, createExecutionContext());
  expect([...result.explicitAcks]).toEqual([id]);
  expect(result.retryMessages).toHaveLength(0);
}

for (const replay of [false, true]) {
  it(replay ? 'one redelivery keeps the second candidate pending' : 'two distinct deliveries complete two candidates', async () => {
    fixtureFetch(undefined, [1, 2].map(i => ({
      id: String(i), reason: 'mention', subject: { title: 'Thread ' + i, url: api + '/issues/' + i, type: 'Issue' },
      repository: { full_name: 'o/r' }, updated_at: timestamp,
    })));
    const sendBatch = vi.spyOn(env.GITHUB_QUEUE!, 'sendBatch').mockResolvedValue(undefined);
    const run = await runDiscovery(env, 'manual', 'fixture-token');
    const messages = sendBatch.mock.calls.flatMap(([parts]) => [...parts].map(part => part.body as QueueMessage));
    expect(messages).toHaveLength(2);
    await deliver(messages[0], 'first', 1);
    await deliver(messages[replay ? 0 : 1], replay ? 'first' : 'second', replay ? 2 : 1);
    await env.DB.prepare("INSERT INTO sessions (id, github_login, access_token, expires_at, created_at) VALUES ('fixture','ade','stub','2999-01-01','2026-01-01')").run();
    const url = 'http://example.com/runs?refresh=started&runId=' + run.runId;
    const response = await SELF.fetch(url, { headers: { Cookie: 'sunrise_session=fixture', Accept: 'application/json' } });
    expect(response.status).toBe(200);
    const props = await response.json() as { notice: { kind: string, message: string } };
    const result = {
      candidates: run.candidateCount,
      processed: await count('SELECT processed_count AS n FROM scan_runs'),
      pending: await count("SELECT COUNT(*) AS n FROM github_changes WHERE processing_status='pending'"),
      cards: await count('SELECT COUNT(*) AS n FROM action_items'),
      evidence: await count('SELECT COUNT(*) AS n FROM item_evidence'), notice: props.notice.kind,
    };
    console.log(JSON.stringify({ replay, ...result, noticeText: props.notice.message }));
    const distinct = replay ? 1 : 2;
    expect(result).toEqual({ candidates: 2, processed: distinct, pending: 2 - distinct, cards: distinct, evidence: distinct, notice: replay ? 'running' : 'success' });
  });
}

for (const update of [false, true]) {
  it(update ? 'updated review evidence stays attached and is removed on resolution' : 'single-version review evidence is removed on resolution', async () => {
    let row = { title: 'Initial review', html_url: 'https://github.com/o/r/pull/7', url: api + '/issues/7', repository_url: api,
      pull_request: { url: api + '/pulls/7' }, user: { login: 'teammate' }, state: 'open', updated_at: timestamp };
    let active = true;
    fixtureFetch(() => active ? [row] : []);
    const inline = { ...env, GITHUB_QUEUE: undefined };
    const scan = () => runDiscovery(inline, 'manual', 'fixture-token');
    expect((await scan()).candidateCount).toBe(1);
    const original = await env.DB.prepare('SELECT id FROM action_items').first<{ id: string }>();
    if (update) {
      row = { ...row, title: 'Updated review', updated_at: secondTimestamp };
      expect((await scan()).candidateCount).toBe(1);
    }
    const current = await env.DB.prepare('SELECT id, title FROM action_items').all<{ id: string, title: string }>();
    expect(current.results).toEqual([{ id: original!.id, title: row.title }]);
    const joined = await count('SELECT COUNT(*) AS n FROM item_evidence e JOIN action_items a ON a.id=e.action_item_id');
    const orphaned = await count('SELECT COUNT(*) AS n FROM item_evidence e LEFT JOIN action_items a ON a.id=e.action_item_id WHERE a.id IS NULL');
    active = false;
    expect((await scan()).candidateCount).toBe(0);
    const result = { joined, orphaned, cardsAfterResolution: await count('SELECT COUNT(*) AS n FROM action_items'),
      evidenceAfterResolution: await count('SELECT COUNT(*) AS n FROM item_evidence') };
    console.log(JSON.stringify({ update, ...result }));
    expect(result).toEqual({ joined: update ? 2 : 1, orphaned: 0, cardsAfterResolution: 0, evidenceAfterResolution: 0 });
  });
}
