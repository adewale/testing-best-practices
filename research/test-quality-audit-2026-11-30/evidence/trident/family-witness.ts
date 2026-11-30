import assert from 'node:assert/strict'
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { execFileSync } from 'node:child_process'
import { campaignPlan } from './unified/campaign-plan.ts'
import { acceptedCompletion } from './unified/davebench-report.ts'

const [credit = 'accepted', order = 'normal'] = process.argv.slice(2)
const cases = ['docs/a.md:1', 'docs/b.md:1', 'docs/c.md:1', 'docs/d.md:1']
const corpus = { commit: 'family-fixture', occurrences: 4, families: ['flowchart', 'flowchart', 'sequence', 'sequence'],
  ...(credit === 'accepted' ? { referenceRejected: { [cases[2]]: 'Parse error on line 1:', [cases[3]]: 'Parse error on line 1:' } } : {}) }
// Run 1 completes both accepted flowcharts; run 2 completes one and both rejected sequences; run 3 completes all four.
function collection(formats: string[]) {
  const lanes = formats.map(format => ({ project: 'fixture', version: '1', format }))
  const runs = lanes.flatMap(lane => [ { run: 1, completed: 2, failures: { 'timeout': '2-3' } }, { run: 2, completed: 3, failures: { 'timeout': '1' } }, { run: 3, completed: 4, failures: {} } ]
    .map(r => ({ ...lane, ...r, boundary: 'fixture API', boundaryKind: 'persistent-api', attempted: 4, failed: 4 - r.completed, timeouts: 4 - r.completed, totalMs: 100 + 15000 * (4 - r.completed) })))
  if (order === 'reverse') runs.reverse()
  return { schema: formats[0] === 'terminal' ? 'davebench-terminal-v2' : 'davebench-simple-v2', state: 'complete', corpus, method: { admission: 'fixture', admissionProfile: 'family-fixture' }, plan: campaignPlan(lanes, cases, 3, 'family-fixture'), runs, blocked: [] }
}
const out = mkdtempSync(join(tmpdir(), 'trident-published-family-'))
const put = (name: string, value: unknown) => writeFileSync(join(out, name), JSON.stringify(value))
const command = (...args: string[]) => {
  console.log(['bun commands.ts', ...args].join(' '))
  execFileSync(process.execPath, ['--no-install', 'commands.ts', ...args], { stdio: 'inherit' })
}
try {
  put('images.json', collection(['svg', 'png']))
  put('terminal.json', collection(['terminal']))
  const release = join(out, 'results/release')
  mkdirSync(join(out, 'results'))
  command('campaign:results', '--images', join(out, 'images.json'), '--terminal', join(out, 'terminal.json'), '--out', release)
  mkdirSync(join(out, 'docs/evidence/benchmark-campaign-2026-11-14'), { recursive: true })
  put('docs/evidence/benchmark-campaign-2026-11-14/catalog.json', { nodes: [{ id: 'fixture', benchmark: { outputs: ['svg','png','terminal'] } }] })
  put('results/release/drawing-correctness.json', { state: 'complete', corpus: { cases: 1 }, blocked: [], formats: ['svg','terminal'], results: ['svg','terminal'].map(format => ({ project: 'fixture', version: '1', format, counts: { correct: 1, incorrect: 0, 'renderer-failure': 0, 'invalid-format': 0, unknown: 0, unrun: 0 } })) })
  put('results/release/mermaid-fidelity.json', { referenceQualifiedCallbacks: 1, blocked: [], results: [{ project: 'fixture', version: '1', counts: { passed: 1, failed: 0, unsupported: 0, 'trident-blocked': 0 } }] })
  command('results:snapshot', '--out', out)
  command('results:snapshot', '--out', out, '--check')
  const report = JSON.parse(readFileSync(join(release, 'report.json'), 'utf8'))
  const text = readFileSync(join(out, 'docs/davebench-families.md'), 'utf8')
  const row = text.split('## SVG')[1].split('## PNG')[0].split('\n').find(line => line.startsWith('| fixture 1 |'))
  console.log(JSON.stringify({ credit: report.credit ?? 'all planned', svgCompletions: report.rankings.svg[0].completed,
    acceptedRepeat: credit === 'accepted' ? acceptedCompletion(report, 'svg').rows[0].run : undefined, row }))
  // Family percentages are over all family occurrences, using the repeat that supplies the league count.
  const expected = credit === 'accepted' ? '| fixture 1 | 50 | 100 |' : '| fixture 1 | 100 | 0 |'
  assert.equal(row, expected)
} finally { rmSync(out, { recursive: true, force: true }) }
