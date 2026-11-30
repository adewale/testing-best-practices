import { readFileSync, writeFileSync } from 'node:fs';
import { expect, it, vi } from 'vitest';
import app from '../src/app';
import type { Env } from '../src/env';
import { createMemoryDb } from './memory-db';

it('names the dead-letter queue assigned to this installation in Runs JSON and HTML', async () => {
  // This pinned .jsonc file is valid JSON. Match the producer binding to its
  // consumer so the expected name comes from the resource being provisioned.
  const manifest = JSON.parse(readFileSync('wrangler.jsonc', 'utf8'));
  const producer = manifest.queues.producers.find((q: { binding: string }) => q.binding === 'GITHUB_QUEUE');
  const consumer = manifest.queues.consumers.find((q: { queue: string }) => q.queue === producer.queue);
  const expected = consumer.dead_letter_queue;
  const db = createMemoryDb();
  await db.prepare("INSERT INTO sessions (id, github_login, github_id, access_token, expires_at, created_at) VALUES ('sid','ade','1','tok','2999-01-01T00:00:00Z','2026-01-01T00:00:00Z')").run();
  const env = { ...manifest.vars, DB: db } as unknown as Env;
  const outbound = vi.fn(() => { throw new Error('Unexpected external request'); });
  vi.stubGlobal('fetch', outbound);
  try {
    const headers = { Cookie: 'sunrise_session=sid' };
    const jsonResponse = await app.request('/runs', { headers: { ...headers, Accept: 'application/json' } }, env);
    const pageResponse = await app.request('/runs', { headers }, env);
    expect(jsonResponse.status).toBe(200);
    expect(pageResponse.status).toBe(200);
    const props = await jsonResponse.json() as { queue: { dlq: string; source: string } };
    const html = await pageResponse.text();
    // The document also embeds serialized JSON. Read visible text separately.
    const text = html.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, '')
      .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, '')
      .split(/<[^>]+>/).map(part => part.trim()).filter(Boolean);
    const index = text.indexOf('DLQ');
    expect(index).toBeGreaterThanOrEqual(0);
    const displayed = text[index + 1];
    const observation = { configured: expected, json: props.queue.dlq, displayed, source: props.queue.source, outboundRequests: outbound.mock.calls.length };
    writeFileSync('queue-display-observation.json', JSON.stringify(observation));
    expect(outbound).not.toHaveBeenCalled();
    expect(props.queue.source).toBe('d1');
    expect.soft(props.queue.dlq).toBe(expected);
    expect.soft(displayed).toBe(expected);
  } finally {
    vi.unstubAllGlobals();
  }
});
