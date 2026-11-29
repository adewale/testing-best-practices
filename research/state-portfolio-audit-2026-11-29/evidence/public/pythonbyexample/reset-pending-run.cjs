// Run from any directory with Node, Playwright, Chromium and Python 3.13.
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const repo = path.resolve(process.argv[2] ?? path.join(__dirname, '../../../sources/pythonbyexample'));
const runner = readFileSync(path.join(repo, 'public/runner.js'));
const runnerDigest = createHash('sha256').update(runner).digest('hex').slice(0, 12);
const renderPages = [
  'import json',
  'from src.app import get_example, render_example_page',
  'example = get_example("hello-world")',
  'print(json.dumps([render_example_page(example),',
  '    render_example_page(example, output="hello world", execution_time_ms=3.0)]))',
].join('\n');
const [initialHtml, completedHtml] = JSON.parse(execFileSync('python3.13', ['-B', '-c', renderPages], { cwd: repo }));

async function observe(page) {
  return page.evaluate(() => ({
    code: document.querySelector('#code-editor').value.trim(),
    busy: document.querySelector('.runner-editor').hasAttribute('aria-busy'),
    runDisabled: document.querySelector('button[type="submit"]').disabled,
    output: document.querySelector('.output-panel code').textContent.trim(),
  }));
}

async function main() {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE || '/usr/bin/chromium' });
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(5000);
    const posts = [];
    await page.route('**/*', async (route) => {
      const req = route.request();
      const url = new URL(req.url());
      if (url.origin !== 'https://example.test') return route.abort();
      if (url.pathname === '/examples/hello-world') {
        if (req.method() === 'GET') return route.fulfill({ contentType: 'text/html', body: initialHtml });
        posts.push(new URLSearchParams(req.postData()).get('code').trim());
        if (posts.length === 1) return; // Held until the real browser fetch is cancelled.
        return route.fulfill({ contentType: 'text/html', body: completedHtml });
      }
      if (url.pathname === `/runner.${runnerDigest}.js`) {
        return route.fulfill({ contentType: 'text/javascript', body: runner });
      }
      return route.abort(); // The supported native textarea is used without the optional editor and styling.
    });
    // Record native fetch rejections. All fetch behavior and AbortSignals pass through unchanged.
    await page.addInitScript(() => {
      const fetch = window.fetch.bind(window);
      window.observedFetchErrors = [];
      window.fetch = async (...args) => {
        try {
          return await fetch(...args);
        } catch (err) {
          window.observedFetchErrors.push(err.name);
          throw err;
        }
      };
    });
    await page.goto('https://example.test/examples/hello-world');
    await page.locator('.share-button').waitFor();
    const initial = await observe(page);
    const run = page.getByRole('button', { name: 'Run', exact: true });
    await page.locator('#code-editor').fill('print("edited")');
    const firstRequest = page.waitForRequest(request => request.method() === 'POST');
    await run.click();
    await firstRequest;
    const pending = await observe(page);
    await page.getByRole('button', { name: 'Reset', exact: true }).click();
    await page.waitForFunction(() => window.observedFetchErrors.includes('AbortError'));
    const afterReset = await observe(page);
    await run.click();
    await page.waitForFunction(() => document.querySelector('.output-panel h3').textContent === 'Output'
      && !document.querySelector('.runner-editor').hasAttribute('aria-busy'));
    const afterSuccessfulRun = await observe(page);
    const fetchErrors = await page.evaluate(() => window.observedFetchErrors);
    console.log(JSON.stringify({ chromium: browser.version(), initial, pending, afterReset, afterSuccessfulRun, posts, fetchErrors }, null, 2));
    assert.equal(initial.output, 'hello world');
    assert.equal(pending.busy, true);
    assert.equal(pending.runDisabled, true);
    assert.equal(afterReset.code, initial.code);
    assert.equal(afterReset.busy, false);
    assert.equal(afterReset.runDisabled, false);
    assert.deepEqual(posts, ['print("edited")', initial.code]);
    assert.deepEqual(fetchErrors, ['AbortError']);
    assert.equal(afterSuccessfulRun.output, 'hello world');
    assert.equal(afterSuccessfulRun.runDisabled, false);
    assert.doesNotMatch(afterReset.output, /Running in a Dynamic Python Worker/, 'A cancelled run must stop reporting that it is running');
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
