import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'

const guide = readFileSync(process.argv[2], 'utf8')
const section = guide.split('### Complete WebSocket Example Pattern\n')[1]
const source = section.match(/^```typescript\n([\s\S]*?)\n```/m)[1]

// The excerpt inherits the runtime context and asks it for accepted sockets.
globalThis.DurableObject = class {
  constructor(ctx) {
    this.ctx = ctx
  }
}
const { ChatRoom } = await import(
  'data:text/javascript;base64,' + Buffer.from(stripTypeScriptTypes(source)).toString('base64')
)

async function observe(recreate) {
  const events = []
  const sender = { send() {} }
  const peer = { send: data => events.push(JSON.parse(data)) }
  let openSockets = [sender, peer]
  const ctx = { getWebSockets: () => openSockets }
  let room = new ChatRoom(ctx, {})
  await room.webSocketMessage(sender, JSON.stringify({ type: 'join', name: 'Ana' }))
  if (recreate) room = new ChatRoom(ctx, {})
  await room.webSocketMessage(sender, JSON.stringify({ type: 'message', text: 'hello' }))
  openSockets = [peer]
  await room.webSocketClose(sender, 1000, '', true)
  return events
}

const control = await observe(false)
const recreated = await observe(true)
console.log(JSON.stringify({ control, recreated }, null, 2))
assert.deepEqual(control, [
  { type: 'user_joined', name: 'Ana' },
  { type: 'chat', from: 'Ana', text: 'hello' },
  { type: 'user_left', name: 'Ana' }
])
assert.deepEqual(recreated, [
  { type: 'user_joined', name: 'Ana' },
  { type: 'chat', text: 'hello' }
])
