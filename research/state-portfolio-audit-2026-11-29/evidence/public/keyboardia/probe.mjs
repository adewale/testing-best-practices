import assert from 'node:assert/strict';
import { existsSync, writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const localPinned = new URL('pinned/', import.meta.url);
const project = process.env.KEYBOARDIA_SOURCE_DIR
  ? pathToFileURL(resolve(process.env.KEYBOARDIA_SOURCE_DIR) + '/')
  : existsSync(localPinned) ? localPinned : new URL('../../../sources/keyboardia/', import.meta.url);
const loaded = new Set();

// Resolve Vite's extensionless local imports using Node's TypeScript support.
registerHooks({
  resolve(specifier, context, next) {
    if (specifier.startsWith('.') && context.parentURL) {
      const url = new URL(specifier, context.parentURL);
      if (!existsSync(url) && existsSync(new URL(`${url}.ts`))) {
        return next(`${specifier}.ts`, context);
      }
    }
    return next(specifier, context);
  },
  load(url, context, next) {
    if (url.startsWith(project.href)) loaded.add(url.substring(project.href.length));
    return next(url, context);
  },
});

const sessionA = '00000000-0000-4000-8000-000000000001';
const sessionB = '00000000-0000-4000-8000-000000000002';
const playerId = '00000000-0000-4000-8000-000000000003';
const storage = new Map();
globalThis.sessionStorage = {
  getItem: key => storage.get(key) ?? null,
  setItem: (key, value) => storage.set(key, value),
};
globalThis.window = {
  location: new URL(`http://local.invalid/s/${sessionA}`),
  history: { pushState(_state, _title, path) { window.location.pathname = path; } },
};
const src = new URL('app/src/', project);
const { MultiplayerConnection, actionToMessage } = await import(new URL('sync/multiplayer.ts', src));
const sessions = await import(new URL('sync/session.ts', src));
const initialState = { tracks: [], tempo: 120, swing: 0, version: 1 };
const snapshot = {
  type: 'snapshot', state: initialState, players: [], playerId, serverSeq: 0,
  immutable: false, snapshotTimestamp: Date.now(),
};

class LocalSocket {
  constructor(url) {
    this.url = new URL(url);
    this.readyState = WebSocket.CONNECTING;
    this.sent = [];
  }

  send(data) {
    assert.equal(this.readyState, WebSocket.OPEN);
    this.sent.push(JSON.parse(data));
  }

  open() {
    this.readyState = WebSocket.OPEN;
    this.onopen?.();
  }

  receive(message) {
    this.onmessage({ data: JSON.stringify(message) });
  }

  close(code = 1000) {
    this.readyState = WebSocket.CLOSED;
    this.onclose?.({ code });
  }
}

async function checkQueue(nextId) {
  const wires = [];
  const trace = [];
  let origin = 'none';
  const label = url => {
    if (url.pathname === `/api/sessions/${sessionA}/ws`) return 'A';
    assert.equal(url.pathname, `/api/sessions/${sessionB}/ws`);
    return 'B';
  };
  const note = (action, phase, socket, sent = []) => {
    const current = label(socket.url);
    const state = {
      phase, session: current,
      pending: client.getQueueSize() ? origin : 'none',
      sentFrom: sent.length ? origin : 'none',
      sentTo: sent.length ? current : 'none',
    };
    trace.push(action ? { action, state } : { state });
  };
  const replacement = Promise.withResolvers();
  const client = new MultiplayerConnection(url => {
    const socket = new LocalSocket(url);
    wires.push(socket);
    if (wires.length === 2) replacement.resolve(socket);
    return socket;
  });
  const frames = [];
  const dispatch = action => frames.push(action);
  try {
    client.connect(sessionA, dispatch);
    const first = wires[0];
    first.open();
    first.receive(snapshot);
    note(null, 'ready', first);
    first.close(1006);
    assert.equal(client.getState().status, 'connecting');
    note('Drop', 'offline', first);
    origin = label(first.url);
    client.send(actionToMessage({ type: 'SET_TEMPO', tempo: 147 }));
    assert.equal(client.getQueueSize(), 1);
    note('Edit', 'offline', first);
    if (nextId !== sessionA) {
      client.disconnect();
      client.connect(nextId, dispatch);
    }
    // In the control, the real reconnect timer creates the replacement socket.
    const second = await replacement.promise;
    assert.equal(second.url.pathname, `/api/sessions/${nextId}/ws`);
    second.open();
    assert.equal(second.sent.some(message => message.type === 'set_tempo'), false);
    note(nextId === sessionA ? 'Retry' : 'Switch', 'awaiting', second);
    second.receive(snapshot);
    const tempoMessages = second.sent.filter(message => message.type === 'set_tempo');
    assert.deepEqual(tempoMessages, [{ type: 'set_tempo', tempo: 147, seq: 1, ack: 0 }]);
    assert.equal(frames.at(-1).tempo, 120);
    assert.equal(client.getQueueSize(), 0);
    const destination = nextId === sessionA ? 'A' : 'B';
    note('Snapshot', 'ready', second, tempoMessages);
    if (process.env.SESSION_QUEUE_RECORD_TRACE === '1') {
      const traceFile = new URL(`model/observed-${destination}.jsonl`, import.meta.url);
      writeFileSync(traceFile, trace.map(step => JSON.stringify(step)).join('\n') + '\n');
    }
    console.log(`Edit queued in A; snapshot in ${destination} = 120 BPM; ${destination} socket received ${JSON.stringify(tempoMessages[0])}`);
  } finally {
    client.disconnect();
  }
}

async function checkActivation(kind, resultStatus) {
  window.location.pathname = `/s/${sessionA}`;
  const postUrl = kind === 'New' ? '/api/sessions' : `/api/sessions/${sessionA}/remix`;
  const calls = [];
  globalThis.fetch = async (url, options) => {
    const method = options.method ?? 'GET';
    calls.push([method, url]);
    if (url === postUrl && method === 'POST') return Response.json({ id: sessionB });
    if (url === `/api/sessions/${sessionA}` && method === 'GET') {
      return Response.json({ id: sessionA, state: initialState });
    }
    assert.equal(url, `/api/sessions/${sessionB}`);
    assert.equal(method, 'GET');
    if (resultStatus === 404) return new Response(null, { status: 404 });
    return Response.json({ id: sessionB, state: initialState });
  };
  await sessions.loadSession(sessionA);
  assert.equal(sessions.getCurrentSessionId(), sessionA);
  // The two separate operations mirror the hook's order without mounting React.
  const navigate = async () => {
    const session = kind === 'New'
      ? await sessions.createSession(initialState)
      : await sessions.remixSession(sessionA);
    sessions.updateUrlWithSession(session.id);
  };
  if (resultStatus === 404) {
    await assert.rejects(navigate, kind === 'New' ? /created but not found/ : /Remixed session not found/);
    assert.equal(window.location.pathname, `/s/${sessionA}`);
  } else {
    await navigate();
    assert.equal(window.location.pathname, `/s/${sessionB}`);
  }
  assert.equal(calls.length, 3);
  assert.equal(sessions.getCurrentSessionId(), sessionB);
  const destination = window.location.pathname.endsWith(sessionB) ? 'B' : 'A';
  console.log(`${kind}: POST allocated B; GET B returned ${resultStatus}; active ID=B, URL=${destination}`);
}

await checkQueue(sessionA);
await checkQueue(sessionB);
for (const kind of ['New', 'Remix']) {
  await checkActivation(kind, 200);
  await checkActivation(kind, 404);
}
if (process.env.KEYBOARDIA_RECORD_INPUTS) {
  // The package boundary influences Node's module-type resolution.
  if (existsSync(fileURLToPath(new URL('app/package.json', project)))) loaded.add('app/package.json');
  writeFileSync(process.env.KEYBOARDIA_RECORD_INPUTS, JSON.stringify([...loaded].sort(), null, 2) + '\n');
}
