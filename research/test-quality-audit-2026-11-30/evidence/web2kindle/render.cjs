// Run inside a fresh copy of the project's source with its locked dependencies.
const fs = require('node:fs');
const path = require('node:path');
const { createRequire, Module } = require('node:module');
const { execFileSync } = require('node:child_process');
const assert = require('node:assert/strict');

const owner = path.resolve('src/browser.ts');
const fromProject = createRequire(owner);
const ts = fromProject('typescript');
const source = fs.readFileSync(owner, 'utf8');
const { outputText } = ts.transpileModule(source, {
  compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS, esModuleInterop: true },
});

// Node supplies a local browser session. Replace only the virtual Workers superclass.
const loaded = new Module(owner);
loaded.filename = owner;
loaded.require = (id) => id === 'cloudflare:workers' ? { DurableObject: class {} } : fromProject(id);
loaded._compile(outputText, owner);
const { BrowserController } = loaded.exports;
const driver = fromProject('@cloudflare/puppeteer/lib/cjs/puppeteer/puppeteer-core.js');
const url = 'http://localhost/field-notes';
const first = 'The morning train reached York.';
const last = 'The evening train reached Bath.';
const article = '<!doctype html><title>Rail journal</title><article><h1>Rail journal</h1>' +
  '<p>The morning train reached York.</p><section style="break-before:page"><h2>Return journey</h2>' +
  '<p>The evening train reached Bath.</p></section></article>';

async function main() {
  const browser = await driver.launch({
    executablePath: '/usr/bin/chromium', pipe: true, headless: 'new',
    args: ['--no-sandbox', '--disable-background-networking', '--disable-dev-shm-usage'],
  });
  try {
    const stored = new Map();
    const storage = { async getAlarm() { return 123; } };
    const cache = { async put(key, data) { stored.set(key, Buffer.from(data)); } };
    const controller = new BrowserController({ storage }, { ARTICLE_CACHE: cache });
    controller.browser = {
      isConnected: () => browser.isConnected(),
      async newPage() {
        const page = await browser.newPage();
        await page.setRequestInterception(true);
        page.on('request', (request) => {
          if (request.url() === url) {
            return request.respond({ status: 200, contentType: 'text/html', body: article });
          }
          return request.abort();
        });
        return page;
      },
    };
    await controller.renderAndCache(url);
    const pdf = stored.get(url);
    assert.ok(pdf, 'missing cached document under the fixture URL');
    const decoded = execFileSync('pdftotext', ['-layout', '-', '-'], { input: pdf, encoding: 'utf8' });
    const info = execFileSync('/usr/bin/pdfinfo', ['-'], { input: pdf, encoding: 'utf8' });
    const pageLines = decoded.split('\f').map((page) => page.trim()).filter(Boolean);
    console.log(JSON.stringify({
      runtime: await browser.version(), pages: info.match(/^Pages:\s+(\d+)/m)[1],
      size: info.match(/^Page size:\s+(.+)/m)[1], decoded: pageLines,
    }));
    assert.ok(decoded.includes(first), 'missing opening sentence from the rendered article');
    assert.ok(decoded.includes(last), 'missing closing sentence from the rendered article');
  } finally {
    await browser.close();
  }
}

main().catch((error) => { console.error(error.message); process.exitCode = 1; });
