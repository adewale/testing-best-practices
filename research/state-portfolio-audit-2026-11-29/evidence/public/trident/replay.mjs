import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const evidenceDir = dirname(fileURLToPath(import.meta.url))
const options = process.argv.slice(2)
const sourceArg = options.find(arg => arg !== '--trace')
const source = sourceArg ? resolve(sourceArg) : resolve(evidenceDir, '../../../sources/trident')
const load = name => import(pathToFileURL(join(source, 'unified', name)).href)
const { writeSnapshot } = await load('results-snapshot.ts')
const { campaignPlan } = await load('campaign-plan.ts')
const { currentBenchmarkResultFiles, threeBenchmarkReport } = await load('three-benchmark-report.ts')
const familyPage = 'docs/davebench-families.md'
const familyLink = '(' + familyPage + ')'
const cases = ['docs/one.md:1', 'docs/two.md:9']
const project = 'demo/renderer'
const version = '1.0.0'

function makeDavebench(recordsFamilies) {
  const completed = recordsFamilies ? 2 : 1
  const corpus = { commit: recordsFamilies ? 'modern' : 'historical', occurrences: 2 }
  if (recordsFamilies) corpus.families = ['flowchart', 'sequence']
  function collect(formats) {
    const lanes = formats.map(format => ({ project, version, format }))
    const runs = lanes.flatMap(lane => [1, 2, 3].map(run => ({
      ...lane, run, boundary: 'fixture public API', attempted: 2, completed,
      failed: 2 - completed, timeouts: 0, totalMs: 12, ...(recordsFamilies ? { failures: {} } : {})
    })))
    const result = { state: 'complete', corpus, method: { admission: 'fixture policy' }, runs, blocked: [] }
    if (recordsFamilies) result.plan = campaignPlan(lanes, cases, 3, cases)
    return result
  }
  return threeBenchmarkReport(collect(['svg', 'png']), collect(['terminal']))
}

const counts = { correct: 2, incorrect: 0, 'renderer-failure': 0, 'invalid-format': 0, unknown: 0, unrun: 0 }
const drawing = {
  state: 'complete', corpus: { cases: 2 }, formats: ['svg', 'terminal'], blocked: [],
  results: ['svg', 'terminal'].map(format => ({ project, version, format, counts })), totals: { ...counts, correct: 4 }
}
const fcounts = { passed: 2, failed: 0, unsupported: 0, 'trident-blocked': 0, 'reference-unqualified': 0, 'upstream-skipped': 0 }
const fidelity = {
  referenceQualifiedCallbacks: 2, selectedFiles: 1, expandedCallbacks: 2, blocked: [],
  results: [project, 'mermaid-js/mermaid'].map(project => ({ project, version, counts: fcounts }))
}
const catalog = { nodes: [project, 'mermaid-js/mermaid'].map(id => ({ id, benchmark: { version, outputs: ['svg', 'terminal'] } })) }

function installInputs(root, report) {
  [report, drawing, fidelity, catalog].forEach((contents, i) => {
    const path = join(root, currentBenchmarkResultFiles[i])
    mkdirSync(dirname(path), { recursive: true })
    writeFileSync(path, JSON.stringify(contents))
  })
}

function observe(root) {
  const read = file => readFileSync(join(root, file), 'utf8')
  const wanted = JSON.parse(read(currentBenchmarkResultFiles[0]))
  const present = existsSync(join(root, familyPage))
  const page = present ? read(familyPage) : ''
  writeSnapshot(root, true)
  return {
    recordsFamilies: Object.hasOwn(wanted.corpus, 'families'),
    currentSvgCompletions: wanted.rankings.svg[0].completed,
    familyPageOnDisk: present,
    familyPageHash: present ? createHash('sha256').update(page).digest('hex') : null,
    familyTableRow: page.split('\n').find(line => line.includes(project)) ?? null,
    leagueLinksToFamilies: read('RESULTS.md').includes(familyLink),
    readmeLinksToFamilies: read('README.md').includes(familyLink),
    snapshotCheckPassed: true
  }
}

const root = mkdtempSync(join(tmpdir(), 'trident-snapshot-review-'))
try {
  const reused = join(root, 'reused')
  const fresh = join(root, 'fresh')
  for (const directory of [reused, fresh]) {
    mkdirSync(directory)
    copyFileSync(join(source, 'README.md'), join(directory, 'README.md'))
  }
  const modern = makeDavebench(true)
  const legacy = makeDavebench(false)
  installInputs(reused, modern)
  writeSnapshot(reused)
  const modernExport = observe(reused)
  assert.equal(modernExport.currentSvgCompletions, 2)
  assert.match(modernExport.familyTableRow, /100 \| 100/)

  const familyText = readFileSync(join(reused, familyPage), 'utf8')
  writeFileSync(join(reused, familyPage), familyText + 'changed by fixture\n')
  assert.throws(() => writeSnapshot(reused, true), /stale: .*davebench-families\.md/)
  writeSnapshot(reused)
  assert.equal(readFileSync(join(reused, familyPage), 'utf8'), familyText)

  installInputs(reused, legacy)
  writeSnapshot(reused)
  const reusedLegacyExport = observe(reused)
  installInputs(fresh, legacy)
  writeSnapshot(fresh)
  const freshLegacyExport = observe(fresh)

  assert.equal(reusedLegacyExport.currentSvgCompletions, 1)
  assert.equal(reusedLegacyExport.leagueLinksToFamilies, false)
  assert.equal(reusedLegacyExport.readmeLinksToFamilies, true)
  assert.equal(reusedLegacyExport.familyPageHash, modernExport.familyPageHash)
  assert.equal(freshLegacyExport.familyPageOnDisk, false)
  assert.equal(readFileSync(join(fresh, 'RESULTS.md'), 'utf8'), readFileSync(join(reused, 'RESULTS.md'), 'utf8'))
  const summary = { node: process.version, detectsEditedModernPage: true, modernExport, reusedLegacyExport, freshLegacyExport }
  const trace = {
    source: 'Pinned writeSnapshot exports to a reused temporary directory. recordsFamilies comes from the input report and familyPageOnDisk comes from the filesystem.',
    steps: [
      { state: 'family-data', facts: modernExport },
      { action: 'publish-legacy', state: 'legacy-data', facts: reusedLegacyExport }
    ]
  }
  console.log(JSON.stringify(options.includes('--trace') ? trace : summary, null, 2))
} finally {
  rmSync(root, { recursive: true, force: true })
}
