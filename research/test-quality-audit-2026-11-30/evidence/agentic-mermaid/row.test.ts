import { expect, test } from 'bun:test'
import { parseSankeyDiagram } from './src/sankey/parser.ts'
import { LocatedParserError } from './src/shared/syntax-error.ts'

// The second flow starts on physical row 5 and finishes on row 6. The
// endpoint pair is shared with an earlier valid flow, so endpoints alone
// cannot tell an author which record to edit.
function records(token: string, ending: string) {
  return ['sankey-beta', '"City', 'Grid",Homes,2', '%% quarterly update', '"City', `Grid",Homes,${token}`]
    .join(ending).split('\n')
}

for (const token of ['1O', '1e999']) {
  test(`diagnostic identifies the start of the rejected record for ${token}`, () => {
    let caught: unknown
    try { parseSankeyDiagram(records(token, '\n')) }
    catch (error) { caught = error }
    expect(caught).toBeInstanceOf(Error)
    if (!(caught instanceof Error)) throw new Error('Expected a diagnostic')
    console.log(JSON.stringify({ token, message: caught.message, parserLine: caught instanceof LocatedParserError ? caught.line : null }))
    expect(caught.message).toContain(token)
    const located = (caught instanceof LocatedParserError && caught.line === 5) || /\b(?:line|row)\s+5\b/i.test(caught.message)
    expect(located).toBe(true)
  })
}

for (const [token, ending] of [['1e3', '\n'], ['1000.', '\r\n']] as const) {
  test(`accepted value ${token} and authored duplicate keep their numeric weights`, () => {
    expect(parseSankeyDiagram(records(token, ending)).links).toEqual([
      { source: 'City\nGrid', target: 'Homes', value: 2 },
      { source: 'City\nGrid', target: 'Homes', value: 1000 },
    ])
  })
}
