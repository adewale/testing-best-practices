import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const { parseRoute } = await import(pathToFileURL(resolve('web/src/router.ts')))
const queries = process.argv[2] === 'controls'
  ? [
      ['/', 'launch'],
      ['/?matchmake=true', 'matchmake'],
      ['/?ref=kids-club&matchmake=true', 'matchmake'],
      ['/?matchmake=true&ref=kids-club', 'matchmake'],
      ['/?matchmake=false', 'launch'],
      ['/?ref=matchmake%3Dtrue', 'launch'],
    ]
  : [
      ['/?ref=matchmake%3Dtrue', 'launch'],
      ['/?ref=matchmake=true', 'launch'],
    ]

for (const [address, expected] of queries) {
  const url = new URL(address, 'https://game.example')
  const actual = parseRoute(url.pathname, url.search).type
  console.log(JSON.stringify({address, parameters: [...url.searchParams], expected, actual}))
  assert.equal(actual, expected, address)
}
