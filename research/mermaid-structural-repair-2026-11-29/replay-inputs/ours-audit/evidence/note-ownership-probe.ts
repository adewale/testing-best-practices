import assert from 'node:assert/strict'
const root = process.cwd()
const { parseMermaid } = await import(root + '/src/parser.ts')
const { layoutGraphSync } = await import(root + '/src/layout-engine.ts')
const { retainPositioned, cachedPositioned } = await import(root + '/src/experimental/position-cache.ts')
const source = 'stateDiagram-v2\n  A --> B\n  note right of B : n #lt;b#gt;important#lt;/b#gt;'
const graph = parseMermaid(source)
const parserReading = graph.stateNotes[0].textContent
assert.ok(parserReading)
const reading = { ...parserReading }
graph.stateNotes[0].textContent = reading
assert.ok(reading)
const original = reading.authored
console.log('before', { authored: original, frozen: Object.isFrozen(reading) })
const positioned = layoutGraphSync(graph)
const family = {}
retainPositioned(family, 'note-owner', { positioned }, undefined, true)
const hit = cachedPositioned(family, 'note-owner')
assert.ok(hit)
console.log('after', { frozen: Object.isFrozen(reading), sameReading: reading === hit.positioned.notes[0].textContent, cachedAuthored: hit.positioned.notes[0].textContent.authored })
reading.authored = 'edited by caller'
assert.equal(reading.authored, 'edited by caller')
assert.equal(hit.positioned.notes[0].textContent.authored, original)
console.log('caller edit succeeded and cached reading retained')
