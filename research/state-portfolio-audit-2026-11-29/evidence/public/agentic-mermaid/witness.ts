import assert from 'node:assert/strict'
import { mutate } from './src/agent/mutate.ts'
import { parseRegisteredMermaid } from './src/agent/parse.ts'
import { serializeMermaid } from './src/agent/serialize.ts'
import { mutateGitGraph } from './src/agent/gitgraph-body.ts'

const source = `gitGraph
  commit id:"base"
  branch feature
  commit id:"fix" msg:"First fix"
  checkout main
  branch maintenance
  cherry-pick id:"fix"
`

function diagram(text: string) {
  const result = parseRegisteredMermaid(text)
  assert.ok(result.ok)
  assert.equal(result.value.body.kind, 'gitgraph')
  return result.value
}

function pick(body) {
  const commit = body.commits.find(commit => commit.source === 'cherry-pick')
  assert.ok(commit)
  assert.deepEqual(commit.parents, ['base', 'fix'])
  assert.equal(commit.cherrySource, 'fix')
  return commit
}

const original = diagram(source)
const originalMessage = 'cherry-picked First fix into maintenance'
assert.equal(pick(original.body).message, originalMessage)

const unrelated = mutate(original, { kind: 'set_commit_message', id: 'base', message: 'Base label' })
assert.ok(unrelated.ok)
assert.equal(unrelated.value.body.commits.find(commit => commit.id === 'base').message, 'Base label')
assert.equal(pick(diagram(serializeMermaid(unrelated.value)).body).message, originalMessage)
console.log('Control: edited the unpicked base commit and round-tripped its diagram.')

const rejected = mutate(original, { kind: 'rename_branch', from: 'absent', to: 'release' })
assert.equal(rejected.ok, false)
assert.equal(rejected.error.code, 'NODE_NOT_FOUND')
console.log('Control: renaming an absent branch returned NODE_NOT_FOUND.')

const cases = [
  {
    op: { kind: 'rename_branch', from: 'maintenance', to: 'release' },
    desiredSource: source.replace('branch maintenance', 'branch release'),
    desiredBranch: 'release',
    desiredMessage: 'cherry-picked First fix into release',
  },
  {
    op: { kind: 'set_commit_message', id: 'fix', message: 'Second fix' },
    desiredSource: source.replace('msg:"First fix"', 'msg:"Second fix"'),
    desiredBranch: 'maintenance',
    desiredMessage: 'cherry-picked Second fix into maintenance',
  },
]

let violations = 0
for (const example of cases) {
  const desired = diagram(example.desiredSource)
  const expected = pick(desired.body)
  assert.equal(expected.branch, example.desiredBranch)
  assert.equal(expected.message, example.desiredMessage)

  const local = mutateGitGraph(original.body, example.op)
  assert.ok(local.ok)
  const result = mutate(original, example.op)
  console.log(JSON.stringify({
    op: example.op,
    directSourceBranch: expected.branch,
    directSourceMessage: expected.message,
    draftBranch: pick(local.value).branch,
    draftMessage: pick(local.value).message,
    publicResult: result.ok ? 'accepted' : result.error,
  }))
  if (!result.ok) {
    violations++
    continue
  }
  assert.equal(pick(result.value.body).message, example.desiredMessage)
  assert.equal(pick(diagram(serializeMermaid(result.value)).body).message, example.desiredMessage)
}
assert.equal(pick(original.body).message, originalMessage)
console.log(`Representable public edits rejected: ${violations} of ${cases.length}.`)
process.exitCode = violations ? 1 : 0
