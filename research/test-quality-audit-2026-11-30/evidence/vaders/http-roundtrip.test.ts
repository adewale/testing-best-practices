import { expect, it, vi } from 'vitest'
import { matchmake } from './web/src/api/roomApi'
import worker, { Matchmaker } from './worker/src/index'

it('returns the registered waiting room through the actual HTTP handler', async () => {
  const stored = new Map()
  let ready: Promise<unknown> = Promise.resolve()
  const context = {
    storage: {
      get: async (key: string) => structuredClone(stored.get(key)),
      put: async (key: string, value: unknown) => stored.set(key, structuredClone(value)),
    },
    blockConcurrencyWhile: (action: () => Promise<unknown>) => ready = action(),
  }
  const registry = new Matchmaker(context as never, {})
  await ready
  expect(await registry.register('CLUB42', 1, 'waiting')).toEqual({ ok: true })

  const environment = { MATCHMAKER: { idFromName: (key: string) => key, get: () => registry } }
  const observed: Array<[string, string, number]> = []
  vi.stubGlobal('fetch', async (input: RequestInfo | URL, init?: RequestInit) => {
    const req = new Request(input, init)
    const response = await worker.fetch(req, environment as never)
    observed.push([req.method, new URL(req.url).pathname, response.status])
    console.log('HTTP observation', JSON.stringify(observed.at(-1)))
    return response
  })
  try {
    const room = await matchmake()
    console.log('Returned room', JSON.stringify(room))
    expect(room).toEqual({
      roomCode: 'CLUB42',
      wsUrl: 'ws://game.example/room/CLUB42/ws',
    })
    expect(observed).toEqual([['GET', '/matchmake', 200]])
  } finally {
    vi.unstubAllGlobals()
  }
})
