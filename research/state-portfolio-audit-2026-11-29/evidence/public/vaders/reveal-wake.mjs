import assert from 'node:assert/strict'
import { registerHooks } from 'node:module'
import { DatabaseSync } from 'node:sqlite'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

// Node 24. The application uses bundler-style TypeScript imports and generates
// its log metadata during the normal build. No production source is changed.
const root = process.argv[2]
  ? pathToFileURL(resolve(process.argv[2]) + '/')
  : new URL('../../../sources/vaders/', import.meta.url)
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier === 'cloudflare:workers') {
      return { url: new URL('worker/src/mocks/cloudflare-workers.ts', root).href, shortCircuit: true }
    }
    if (specifier === './buildInfo') {
      return { url: 'data:text/javascript,export const BUILD_INFO = {}', shortCircuit: true }
    }
    if (specifier.startsWith('.') && !specifier.endsWith('.ts') && context.parentURL?.startsWith(root.href)) {
      return nextResolve(specifier + '.ts', context)
    }
    return nextResolve(specifier, context)
  },
})
const { GameRoom } = await import(new URL('worker/src/GameRoom.ts', root))

function brief(state) {
  return {
    phase: state.status, tick: state.tick, wave: state.wave, score: state.score,
    aliens: state.entities.filter(entity => entity.kind === 'alien' && entity.alive).length,
  }
}

async function run(wakeAtReveal) {
  const db = new DatabaseSync(':memory:')
  let lastSync, attachment, constructorReady, due
  const events = []
  const socket = {
    send(raw) {
      const msg = JSON.parse(raw)
      if (msg.type === 'sync') lastSync = msg.state
      if (msg.type === 'event') events.push(msg)
      if (msg.type === 'error') throw Error(msg.message)
    },
    serializeAttachment(value) { attachment = structuredClone(value) },
    deserializeAttachment() { return structuredClone(attachment) },
  }
  const ctx = {
    storage: {
      sql: {
        exec(sql, ...args) {
          if (sql.trimStart().startsWith('CREATE TABLE')) {
            db.exec(sql)
            return { toArray: () => [] }
          }
          const rows = db.prepare(sql).all(...args)
          return { toArray: () => rows }
        },
      },
      async setAlarm(at) { due = at },
      async getAlarm() { return due ?? null },
    },
    getWebSockets() { return [socket] },
    getWebSocketAutoResponseTimestamp() { return null },
    setWebSocketAutoResponse() {},
    blockConcurrencyWhile(fn) { constructorReady = fn() },
  }
  const env = { MATCHMAKER: { idFromName: name => name, get: () => ({ async register() {} }) } }
  let room = new GameRoom(ctx, env)
  await constructorReady
  const init = await room.fetch(new Request('https://local.invalid/init', {
    method: 'POST', body: JSON.stringify({ roomCode: 'TEST01' }),
  }))
  assert.equal(init.status, 200)
  await room.webSocketMessage(socket, JSON.stringify({ type: 'join', name: 'Ada' }))
  await room.webSocketMessage(socket, JSON.stringify({ type: 'start_solo' }))
  assert.equal(lastSync.status, 'wipe_hold')

  async function tick() {
    assert.equal(typeof due, 'number', 'game requested its next alarm')
    due = undefined
    await room.alarm()
  }
  async function until(phase) {
    for (let ticks = 0; lastSync.status !== phase && ticks < 100; ticks++) await tick()
    assert.equal(lastSync.status, phase)
  }
  await until('wipe_reveal')
  const liveReveal = brief(lastSync)
  const savedReveal = brief(JSON.parse(db.prepare('SELECT data FROM game_state WHERE id = 1').get().data))
  if (wakeAtReveal) {
    room = new GameRoom(ctx, env)
    await constructorReady
  }
  await until('playing')
  const firstPlaying = brief(lastSync)
  await tick()
  const observed = {
    liveReveal, savedReveal, firstPlaying, nextSync: brief(lastSync),
    clearedWaves: events.filter(event => event.name === 'wave_complete').map(event => event.data.wave),
  }
  db.close()
  return observed
}

const control = await run(false)
const restored = await run(true)
console.log(JSON.stringify({ control, restored }, null, 2))

assert.ok(control.liveReveal.aliens > 0)
assert.equal(control.firstPlaying.aliens, control.liveReveal.aliens)
assert.equal(control.nextSync.wave, 1)
assert.deepEqual(control.clearedWaves, [])
assert.deepEqual(restored.liveReveal, control.liveReveal)
assert.equal(restored.savedReveal.aliens, 0)
assert.equal(restored.firstPlaying.aliens, 0)
assert.equal(restored.nextSync.wave, 2)
assert.equal(restored.nextSync.score, 0)
assert.deepEqual(restored.clearedWaves, [1])
