import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import test from 'node:test'

const sourceRoot = resolve(process.argv[2] || '.')
const { default: worker } = await import(pathToFileURL(resolve(sourceRoot, 'src/worker.js')))
const files = {
  '/': { body: await readFile(resolve(sourceRoot, 'index.html'), 'utf8'), type: 'text/html' },
  '/site.md': { body: await readFile(resolve(sourceRoot, 'site.md'), 'utf8'), type: 'text/markdown' }
}

for (const [name, accept, expectedPath] of [
  ['HTML only', 'text/html', '/'],
  ['Markdown preferred', 'text/markdown, text/html;q=0.5', '/site.md'],
  ['Markdown lower priority', 'text/html, text/markdown;q=0.2', '/'],
  ['Markdown unacceptable', 'text/html, text/markdown;q=0', '/']
]) {
  test(name, async () => {
    let selectedPath
    const assets = {
      async fetch(request) {
        selectedPath = new URL(request.url).pathname
        const file = files[selectedPath]
        assert.ok(file, `Unexpected asset path ${selectedPath}`)
        return new Response(file.body, { headers: { 'Content-Type': file.type } })
      }
    }
    const request = new Request('https://site.example/', { headers: { Accept: accept } })
    const response = await worker.fetch(request, { ASSETS: assets })
    const body = await response.text()
    const observed = {
      path: selectedPath,
      status: response.status,
      type: response.headers.get('content-type'),
      marker: response.headers.get('x-agent-markdown'),
      bodyIsExpectedAsset: body === files[expectedPath].body
    }
    assert.deepEqual(observed, {
      path: expectedPath,
      status: 200,
      type: files[expectedPath].type,
      marker: expectedPath === '/site.md' ? 'negotiated' : null,
      bodyIsExpectedAsset: true
    })
  })
}
