// Run with the pinned source directory as the optional first argument.
const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");
const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");

const source = process.argv[2] || path.resolve(__dirname, "../../../sources/visivotab");
const origin = "http://visivotab.invalid";
const revision = "55ec3af17b29f440d7a5f60a6b5c642095042fd3";
const hashes = {
  "manifest.json": "8487b9831efd523b01173c20bdfff1b0086cfd4b",
  "background.html": "b918ad9c60143dbdb472088052fa4f2d161bf284",
  "flickrset.html": "528be83e753b0926e63366783f806302662e8223",
};

function pinnedFile(name) {
  const bytes = fs.readFileSync(path.join(source, name));
  const hash = createHash("sha1").update("blob " + bytes.length + "\0").update(bytes).digest("hex");
  assert.equal(hash, hashes[name], "Git blob for " + name);
  return bytes;
}

async function run() {
  const manifest = JSON.parse(pinnedFile("manifest.json"));
  const backgroundPath = manifest.background_page;
  const tabPath = manifest.chrome_url_overrides.newtab;
  const pages = new Map([backgroundPath, tabPath].map(name => ["/" + name, pinnedFile(name)]));
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_BIN || "/usr/bin/chromium",
    args: ["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND"],
  });
  try {
    const context = await browser.newContext({ serviceWorkers: "block" });
    await context.addInitScript(() => {
      window.chrome.management = { getAll(callback) { queueMicrotask(() => callback([])); } };
    });
    let announceRequest;
    const requestStarted = new Promise(resolve => { announceRequest = resolve; });
    let releaseResponse;
    const pending = new Promise(resolve => { releaseResponse = resolve; });
    let catalogIsEmpty = false;
    await context.route("**/*", async route => {
      const url = new URL(route.request().url());
      if (url.origin === origin && pages.has(url.pathname)) {
        return route.fulfill({ contentType: "text/html", body: pages.get(url.pathname) });
      }
      if (url.hostname === "api.flickr.com" && url.pathname === "/services/rest/") {
        announceRequest();
        await pending;
        const photo = '<photo id="17" title="Garden" width_o="1" url_o="' + origin + '/photo.svg"/>';
        return route.fulfill({
          headers: { "access-control-allow-origin": "*", "content-type": "application/xml" },
          body: '<rsp stat="ok"><photoset>' + (catalogIsEmpty ? "" : photo) + "</photoset></rsp>",
        });
      }
      if (url.href === origin + "/photo.svg") {
        return route.fulfill({
          contentType: "image/svg+xml",
          body: '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>',
        });
      }
      if (url.href === "https://apis.google.com/js/plusone.js") {
        return route.fulfill({ contentType: "text/javascript", body: "window.gapi = { plusone: { go() {} } };" });
      }
      return route.abort();
    });

    const background = await context.newPage();
    await background.addInitScript(() => {
      // Only the background scheduler is stepped manually. Each turn runs the
      // callback previously registered by production code at its stated delay.
      window.auditTimers = [];
      window.setTimeout = (callback, delay) => window.auditTimers.push({ callback, delay });
    });
    await background.goto(origin + "/" + backgroundPath, { waitUntil: "domcontentloaded" });
    await requestStarted;

    async function openTab() {
      const page = await context.newPage();
      const errors = [];
      page.on("pageerror", error => errors.push({ name: error.name, message: error.message }));
      await page.goto(origin + "/" + tabPath, { waitUntil: "load" });
      return { page, errors };
    }
    const tabPhotos = page => page.locator("#bg img").count();
    function measureCache() {
      return background.evaluate(() => ({
        records: JSON.parse(localStorage.photoCache).length,
        backgroundImageElements: document.body.querySelectorAll("image, img").length,
        nextDelay: window.auditTimers[0]?.delay ?? null,
      }));
    }
    function tick(count) {
      return background.evaluate(turns => {
        for (let i = 0; i < turns; i++) window.auditTimers.shift().callback();
      }, count);
    }

    const cold = await openTab();
    assert.equal(await tabPhotos(cold.page), 0);
    assert.equal(cold.errors[0]?.name, "SyntaxError");
    console.log("cold", JSON.stringify({ images: 0, errors: cold.errors }));
    releaseResponse();
    await background.waitForFunction(() => localStorage.getItem("photoCache") && JSON.parse(localStorage.photoCache).length === 1);
    const warm = await openTab();
    await warm.page.waitForFunction(() => document.querySelector("#bg img")?.style.opacity === "1");
    const shown = await warm.page.locator("#bg img").getAttribute("src");
    assert.equal(shown, origin + "/photo.svg");
    assert.equal(await warm.page.locator("#wrapper").getAttribute("href"), "http://www.flickr.com/photos/adewale_oshineye/17");
    assert.deepEqual(warm.errors, []);
    assert.equal(await tabPhotos(cold.page), 0);
    console.log("ready", JSON.stringify({ freshTabPhoto: shown, originalTabImages: 0, errors: warm.errors }));

    await tick(29);
    const filled = await measureCache();
    await tick(1);
    const firstEviction = await measureCache();
    await tick(2);
    const later = await measureCache();
    assert.deepEqual(filled, { records: 30, backgroundImageElements: 30, nextDelay: 500 });
    assert.deepEqual(firstEviction, { records: 30, backgroundImageElements: 31, nextDelay: 300000 });
    assert.deepEqual(later, { records: 30, backgroundImageElements: 33, nextDelay: 300000 });
    console.log("rotation", JSON.stringify({ filled, firstEviction, later }));

    catalogIsEmpty = true;
    const errorEvent = background.waitForEvent("pageerror");
    await background.reload({ waitUntil: "load" });
    const refreshError = await errorEvent;
    const refreshed = await measureCache();
    const afterEmpty = await openTab();
    assert.equal(refreshError.name, "TypeError");
    assert.deepEqual(refreshed, { records: 0, backgroundImageElements: 0, nextDelay: null });
    assert.equal(afterEmpty.errors[0]?.name, "TypeError");
    assert.equal(await tabPhotos(afterEmpty.page), 0);
    console.log("empty refresh", JSON.stringify({
      previousRecords: later.records, refreshed, backgroundError: refreshError.message,
      newTabImages: 0, tabErrors: afterEmpty.errors,
    }));
    console.log("observations verified", revision, "Chromium", browser.version());
  } finally {
    await browser.close();
  }
}

run().catch(error => { console.error(error); process.exitCode = 1; });
