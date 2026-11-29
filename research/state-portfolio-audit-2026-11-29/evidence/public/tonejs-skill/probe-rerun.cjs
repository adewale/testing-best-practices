const assert = require('node:assert/strict');
const path = require('node:path');

async function main() {
  const [repo, toneBuild, playwright, chrome] = process.argv.slice(2);
  const { chromium } = require(path.resolve(playwright));
  const browser = await chromium.launch({ executablePath: chrome });
  try {
    const page = await browser.newPage();
    const base = 'https://tone-audit.test';
    const scripts = path.join(repo, 'skills/tonejs/scripts');
    const resources = new Map([
      ['/probes.html', [path.join(scripts, 'probes.html'), 'text/html']],
      ['/probes.js', [path.join(scripts, 'probes.js'), 'text/javascript']],
      ['/Tone.js', [toneBuild, 'text/javascript']],
    ]);
    await page.route(/^https?:/, route => {
      const url = new URL(route.request().url());
      const resource = url.origin === base && resources.get(url.pathname);
      return resource ? route.fulfill({ path: resource[0], contentType: resource[1] }) : route.abort();
    });
    await page.goto(`${base}/probes.html?src=Tone.js`);
    await page.waitForFunction(() => !document.getElementById('run').disabled);
    const baseline = await page.evaluate(() => {
      window.initialContext = Tone.getContext();
      return { version: Tone.version, offline: Tone.getContext().isOffline };
    });
    async function runAll() {
      await page.locator('#run').click();
      await page.waitForFunction(() => !document.getElementById('run').disabled, null, { timeout: 30000 });
      return page.evaluate(() => ({
        sameContext: Tone.getContext() === window.initialContext,
        offline: Tone.getContext().isOffline,
        result: document.querySelector('#summary').textContent,
        claims: Object.fromEntries([...document.querySelectorAll('#out tr')].map(row => {
          const [verdict, id, detail] = [...row.cells].map(cell => cell.textContent);
          return [id, { verdict, detail }];
        })),
      }));
    }
    const first = await runAll();
    const second = await runAll();
    await page.evaluate(() => Tone.setContext(window.initialContext));
    const restored = await runAll();
    const isolated = await page.evaluate(async () => {
      Tone.setContext(window.initialContext);
      const probe = window.TONE_PROBES.find(p => p.id === 'delay-length-capped-at-construction');
      const result = await probe.run();
      return { pass: result.pass, sameContext: Tone.getContext() === window.initialContext, offline: Tone.getContext().isOffline };
    });
    const summarize = observation => ({
      sameContext: observation.sameContext, offline: observation.offline, result: observation.result,
      count: Object.keys(observation.claims).length,
      delay: observation.claims['delay-length-capped-at-construction'].verdict,
      timing: observation.claims['omitted-time-means-now'],
      failures: Object.entries(observation.claims).filter(([, result]) => result.verdict === 'FAIL').map(([id]) => id),
    });
    console.log(JSON.stringify({baseline, first: summarize(first), second: summarize(second), restored: summarize(restored), isolated}, null, 2));
    assert.equal(baseline.offline, false);
    assert.equal(first.claims['delay-length-capped-at-construction'].verdict, 'PASS');
    assert.equal(first.claims['omitted-time-means-now'].verdict, 'PASS');
    assert.equal(first.sameContext, false);
    assert.equal(first.offline, true);
    assert.equal(second.claims['omitted-time-means-now'].verdict, 'FAIL');
    assert.equal(restored.claims['omitted-time-means-now'].verdict, 'PASS');
    assert.deepEqual(isolated, {pass: true, sameContext: false, offline: true});
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
