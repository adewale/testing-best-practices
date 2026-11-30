import { readFile } from 'node:fs/promises'
import { unstable_startWorker } from 'wrangler'

const worker = await unstable_startWorker({
  config: 'wrangler.json',
  dev: { server: { port: 0 }, inspector: false, persist: false, logLevel: 'none' }
})

try {
  const get = path => worker.fetch(new URL(path, 'http://design.test').href, { redirect: 'manual' })
  const examples = await get('/examples.json')
  const published = await examples.json()
  const bundle = published.examples.find(example => example.id === 'pricing-calculator')
  const paths = bundle?.fetch ?? []
  // The human-facing task guide lists these three calculator resources at index.html:434.
  const missing = ['/tokens.json', '/components.md', '/prompting.md'].filter(path => !paths.includes(path))
  const fetched = []
  for (const path of paths) {
    const response = await get(path)
    await response.text()
    fetched.push({ path, status: response.status })
  }
  // The source manifest names this file as the canonical body for /prompting.md.
  const prompting = await get('/prompting.md')
  const matchesSource = (await prompting.text()) === await readFile('docs/PROMPTING.md', 'utf8')
  console.log(JSON.stringify({ examplesStatus: examples.status, bundle: bundle?.id, fetched, missing, promptingStatus: prompting.status, matchesSource }))
  if (examples.status !== 200 || !bundle || missing.length || fetched.some(result => result.status !== 200) || prompting.status !== 200 || !matchesSource) process.exitCode = 1
} finally {
  await worker.dispose()
}
