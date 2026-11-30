import { expect, it } from 'vitest';
import { seedIssue } from './helpers-d1';
import { fakeAi, fakeVectorize, searchDb, searchRoute } from './helpers-search-route';

it('a second qualifying chunk promotes its issue in the search response', async () => {
  const db = searchDb();
  for (const [number, id] of ['single', 'multiple'].entries()) {
    await seedIssue(db, {
      id,
      issue_number: number + 1,
      title: id === 'single' ? 'An atlas' : 'A notebook',
      source_url: 'https://example.com/' + id,
    });
  }

  const chunk = (issue: string, index: number, score: number) => ({
    id: issue + '-' + index,
    score,
    metadata: { issue_id: issue, section_label: 'lens', chunk_text: 'An excerpt' },
  });
  const initial = [chunk('single', 0, 0.94), chunk('multiple', 0, 0.87)];
  const cases = [
    { name: 'one chunk each', matches: initial, ids: ['single', 'multiple'] },
    { name: 'second qualifying chunk', matches: [...initial, chunk('multiple', 1, 0.82)], ids: ['multiple', 'single'] },
  ];
  for (const fixture of cases) {
    const result = await searchRoute(
      { DB: db, AI: fakeAi(), VECTORIZE: fakeVectorize(fixture.matches) },
      'paperclips', { debug: 'true' },
    );
    expect(result.status).toBe(200);
    const observed = result.body.results.map((row: any) => ({
      id: row.issue_id, retrievalRank: row.debug.semantic_rank,
      score: row.debug.final_score, boosts: row.debug.applied_boosts,
      matchedBy: row.matched_by,
    }));
    console.log(JSON.stringify({ fixture: fixture.name, observed }));
    expect(observed.map((row: any) => row.matchedBy)).toEqual([['vector'], ['vector']]);
    expect(observed.map((row: any) => row.id), fixture.name).toEqual(fixture.ids);
  }
});
