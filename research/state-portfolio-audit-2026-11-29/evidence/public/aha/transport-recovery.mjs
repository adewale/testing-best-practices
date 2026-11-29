import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { createServer } from 'node:http'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'
import { aha } from '../../../sources/aha/clients/typescript/aha-mcp.ts'
import { AhaMcpError, connectStdio } from '../../../sources/aha/clients/typescript/transports/stdio.ts'
import { connectHTTP } from '../../../sources/aha/clients/typescript/transports/http.ts'

const capabilities = {
  schema: 'aha.mcp.v2',
  http_schema: 'aha.http.v2',
  required_features: ['read-only-v1', 'strict-input-v1', 'structured-errors-v1'],
  tools: ['aha_capabilities', 'analyse_failure_trajectory', 'analyse_failures', 'overview',
    'search', 'show', 'status', 'workspace_conflicts', 'workspace_size', 'workspace_verify'],
}

function toolResult(value) {
  return { content: [{ type: 'text', text: JSON.stringify(value) }] }
}

async function runPeer() {
  let statusCalls = 0
  for await (const line of createInterface({ input: process.stdin })) {
    const { id, method, params } = JSON.parse(line)
    if (method === 'notifications/initialized') continue

    let result
    if (method === 'initialize') {
      result = { protocolVersion: '2024-11-05', capabilities: { tools: {} },
        serverInfo: { name: 'local-lifecycle-fixture', version: '1' } }
    } else if (method === 'tools/list') {
      result = { tools: capabilities.tools.map(name => ({ name, inputSchema: { type: 'object' } })) }
    } else if (method === 'tools/call' && params.name === 'aha_capabilities') {
      result = toolResult(capabilities)
    } else if (method === 'tools/call' && params.name === 'status') {
      if (++statusCalls === 2) process.exit(0)
      result = toolResult({ sessions: 17 })
    } else {
      throw new Error('Unexpected peer request ' + method)
    }
    process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n')
  }
}

async function stdioProof() {
  const peer = spawn(process.execPath, [fileURLToPath(import.meta.url), 'peer'], {
    stdio: ['pipe', 'pipe', 'inherit'],
  })
  const closed = once(peer, 'close')
  try {
    const tools = aha(await connectStdio(peer.stdin, peer.stdout))
    const initial = await tools.status()
    assert.equal(initial.sessions, 17)
    console.log('open: first status returned sessions=17')

    await assert.rejects(tools.status(), error =>
      error instanceof AhaMcpError && error.code === 'transport_closed')
    const [exitCode, signal] = await closed
    assert.equal(exitCode, 0)
    assert.equal(signal, null)
    assert.equal(peer.stdout.readableEnded, true)
    assert.equal(peer.stdin.destroyed, true)
    console.log('EOF: in-flight status rejected transport_closed; peer exited 0 and both pipes closed')

    const newCall = tools.status().then(
      () => 'fulfilled',
      error => error instanceof AhaMcpError ? error.code : String(error),
    )
    // A listener for beforeExit does not keep Node alive. It runs once the
    // real pipes are closed and no scheduled work can deliver a reply.
    const quiescence = once(process, 'beforeExit').then(() => 'pending at event-loop quiescence')
    const outcome = await Promise.race([newCall, quiescence])
    console.log('after EOF: subsequent status = ' + outcome)
    assert.equal(outcome, 'transport_closed', 'a later call must report the documented peer closure')
  } finally {
    if (peer.exitCode === null && peer.signalCode === null) peer.kill()
  }
}

async function httpProof() {
  const requests = []
  let statusUnavailable = false
  const server = createServer((request, response) => {
    requests.push(request.url)
    response.setHeader('Content-Type', 'application/json')
    if (request.url === '/api/v2/capabilities') return response.end(JSON.stringify(capabilities))
    if (request.url === '/api/v2/status' && !statusUnavailable) {
      return response.end(JSON.stringify({ sessions: 17 }))
    }
    response.statusCode = request.url === '/api/v2/status' ? 503 : 404
    response.end(JSON.stringify({ error: { code: 'unavailable', message: 'temporarily unavailable' } }))
  })
  const listen = port => new Promise((resolve, reject) => {
    server.once('error', reject)
    server.listen(port, '127.0.0.1', () => {
      server.off('error', reject)
      resolve()
    })
  })
  // Allocate a free loopback port, then release it before the first client call.
  // The same address subsequently hosts the small fixture dashboard.
  await listen(0)
  const { port } = server.address()
  await new Promise(resolve => server.close(resolve))
  const client = () => aha(connectHTTP('http://127.0.0.1:' + port))
  const original = client()
  await assert.rejects(original.status(), error => error.cause?.code === 'ECONNREFUSED')
  console.log('stopped: original status rejected ECONNREFUSED on initial capability negotiation')
  await listen(port)
  try {
    const retried = await original.status().then(value => value.sessions, error => error.cause?.code ?? error.message)
    const retryRequests = requests.length
    console.log('listening: same client status = ' + retried + ', dashboard requests = ' + retryRequests)

    const fresh = client()
    assert.equal((await fresh.status()).sessions, 17)
    assert.deepEqual(requests.slice(retryRequests), ['/api/v2/capabilities', '/api/v2/status'])
    console.log('listening: fresh client negotiated, fetched status and returned sessions=17')

    statusUnavailable = true
    await assert.rejects(fresh.status(), /temporarily unavailable/)
    statusUnavailable = false
    assert.equal((await fresh.status()).sessions, 17)
    assert.deepEqual(requests.slice(-2), ['/api/v2/status', '/api/v2/status'])
    console.log('negotiated client: ordinary status returned 503, same-client retry then returned sessions=17')
    assert.equal(retried, 17, 'a caller retry after a temporary outage should reach the available dashboard')
  } finally {
    const closed = once(server, 'close')
    server.close()
    server.closeAllConnections()
    await closed
  }
}

switch (process.argv[2]) {
  case 'peer': await runPeer(); break
  case 'stdio': await stdioProof(); break
  case 'http': await httpProof(); break
  default: throw new Error('Usage: node transport-recovery.mjs stdio|http')
}
