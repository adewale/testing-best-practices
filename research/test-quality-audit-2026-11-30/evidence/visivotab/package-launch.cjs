// Chromium loader check over loopback. Pass the verified PR source directory and one mode.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const http = require('node:http');
const path = require('node:path');
const { chromium } = require('playwright');
const [source, mode] = process.argv.slice(2);
assert.ok(source && ['as-shipped', 'module'].includes(mode));
const fixture = {
  src: 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==',
  id: '47', title: 'Garden path', owner: 'adewale_oshineye', ownername: 'Adewale Oshineye'
};

// Give the HTTP service worker the extension API surface it needs in both trials.
// The PR worker body and its imported module stay intact. The install event
// calls the worker's registered listener. Cache Storage carries its observed alarm.
const host = `
const state = {};
globalThis.chrome = {
  runtime: {
    onInstalled: {addListener(fn) { self.addEventListener('install', event => event.waitUntil(fn())); }},
    onStartup: {addListener() {}}
  },
  storage: {local: {async get() {return {...state};}, async set(delta) {Object.assign(state, delta);}}},
  alarms: {
    onAlarm: {addListener() {}},
    async create(name) {const cache = await caches.open('audit'); await cache.put('/observed-alarm', new Response(name));}
  }
};
globalThis.fetch = async () => ({ok: true, json: async () => ({stat: 'ok', photoset: {photo: []}})});
`;

async function run() {
  const manifest = JSON.parse(await fs.readFile(path.join(source, 'manifest.json')));
  const tabPath = '/' + manifest.chrome_url_overrides.newtab;
  const workerPath = '/' + manifest.background.service_worker;
  const files = new Map();
  for (const name of [tabPath, workerPath, '/flickrset.js', '/src/newtab.js', '/src/photo-cache.js']) {
    files.set(name, await fs.readFile(path.join(source, name), 'utf8'));
  }
  files.set(workerPath, host + files.get(workerPath));
  if (mode === 'module') {
    manifest.background.type = 'module';
    const old = '<script src="flickrset.js">';
    assert.equal(files.get(tabPath).split(old).length, 2);
    files.set(tabPath, files.get(tabPath).replace(old, '<script type="module" src="flickrset.js">'));
  }
  files.set('/', '<!doctype html><title>Worker host</title>');
  const server = http.createServer((req, res) => {
    if (!files.has(req.url)) {res.writeHead(404).end(); return;}
    res.setHeader('Content-Type', req.url.endsWith('.js') ? 'text/javascript' : 'text/html');
    res.end(files.get(req.url));
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = 'http://127.0.0.1:' + server.address().port;
  let browser;
  try {
    browser = await chromium.launch({
      executablePath: process.env.CHROMIUM_BIN || '/usr/bin/chromium',
      args: ['--disable-background-networking', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
             '--proxy-server=127.0.0.1:1', '--proxy-bypass-list=127.0.0.1']
    });
    const context = await browser.newContext();
    await context.addInitScript(photo => {
      window.chrome.storage = {local: {async get() {return {photoCache: [photo], showTitle: true, showOwner: true};}}};
    }, fixture);
    const tab = await context.newPage();
    const pageErrors = [];
    tab.on('pageerror', e => pageErrors.push(e.message));
    await tab.goto(origin + tabPath, {waitUntil: 'load'});
    const seen = await tab.evaluate(() => ({
      images: document.querySelectorAll('#bg img').length,
      correctPhoto: document.querySelector('#bg img')?.getAttribute('src') ?? null,
      href: document.querySelector('#wrapper').getAttribute('href'),
      canonical: document.querySelector('link[rel=canonical]')?.href ?? null,
      credit: document.querySelector('#wrapper').textContent
    }));
    const workerPage = await context.newPage();
    await workerPage.goto(origin);
    const session = await context.newCDPSession(workerPage);
    const workerErrors = [];
    session.on('ServiceWorker.workerErrorReported', ({errorMessage}) => workerErrors.push(errorMessage.errorMessage));
    await session.send('ServiceWorker.enable');
    const worker = await workerPage.evaluate(async ({workerPath, type}) => {
      try {
        await navigator.serviceWorker.register(workerPath, type === undefined ? {} : {type});
        await navigator.serviceWorker.ready;
        const alarm = await caches.match('/observed-alarm');
        return {registered: true, alarm: alarm ? await alarm.text() : null};
      } catch (error) {
        return {registered: false, reason: error.message.replace(location.origin, '<loopback>').replace(location.origin, '<loopback>')};
      }
    }, {workerPath, type: manifest.background.type});
    console.log(JSON.stringify({mode, chromium: browser.version(), pageErrors, ...seen, worker, workerErrors}, null, 2));
    assert.deepEqual(pageErrors, [], 'new-tab entry evaluates');
    assert.equal(seen.images, 1);
    assert.equal(seen.correctPhoto, fixture.src);
    assert.equal(seen.href, 'https://www.flickr.com/photos/adewale_oshineye/47');
    assert.equal(seen.canonical, seen.href);
    assert.equal(seen.credit, 'Garden path by Adewale Oshineye');
    assert.deepEqual(worker, {registered: true, alarm: 'refreshPhotoCache'}, 'worker registers its refresh alarm');
  } finally {
    if (browser) await browser.close();
    await new Promise(resolve => server.close(resolve));
  }
}
run().catch(error => { console.error(error.message); process.exitCode = 1; });
