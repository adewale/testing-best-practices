const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

async function checkForm({ chromium, browserBin, origin, article, source, submit }) {
  const browser = await chromium.launch({
    executablePath: browserBin,
    headless: true,
    args: ['--disable-background-networking', '--host-resolver-rules=MAP * ~NOTFOUND']
  });
  const html = fs.readFileSync(path.join(source, 'public/index.html'), 'utf8');
  const delayedEmail = 'accepted@example.invalid';
  // HTML email validation accepts this single-label local domain. The pinned
  // Worker's Zod schema rejects it, furnishing a real, ordinary HTTP 400.
  const currentEmail = 'reader@local';
  const failure = 'Could not send article to your Kindle';
  const success = 'Article is being sent to your Kindle!';
  const replies = [];
  const held = Promise.withResolvers();
  try {
    const context = await browser.newContext({ serviceWorkers: 'block' });
    const page = await context.newPage();
    page.setDefaultTimeout(6000);
    await page.route('**/*', async route => {
      const request = route.request();
      const url = new URL(request.url());
      if (url.origin === origin && url.pathname === '/') {
        return route.fulfill({ contentType: 'text/html', body: html });
      }
      if (url.origin === origin && url.pathname === '/send' && request.method() === 'POST') {
        const { email } = request.postDataJSON();
        const response = await submit(request.postData());
        const body = await response.text();
        replies.push({ email, http: response.status });
        if (email === delayedEmail) await held.promise;
        return route.fulfill({ status: response.status, headers: { 'content-type': response.headers.get('content-type') }, body });
      }
      if (request.resourceType() === 'stylesheet') {
        return route.fulfill({ contentType: 'text/css', body: '.hidden { display: none; }' });
      }
      return route.abort('blockedbyclient');
    });
    async function send(email) {
      await page.locator('#url').fill(article);
      await page.locator('#kindle-email').fill(email);
      const pending = page.waitForRequest(req => new URL(req.url()).pathname === '/send');
      await page.getByRole('button', { name: 'Send to Kindle' }).click();
      await pending;
    }
    async function message(text) {
      await page.waitForFunction(expected => document.getElementById('messageText').textContent === expected, text);
      assert.ok(await page.locator('#message').isVisible());
      return page.locator('#messageText').innerText();
    }
    await page.goto(origin);
    await send(currentEmail);
    const control = await message(failure);
    assert.deepEqual(replies, [{ email: currentEmail, http: 400 }]);
    console.log(JSON.stringify({ formControl: currentEmail, http: replies[0].http, visible: control }));

    await page.reload();
    replies.length = 0;
    await send(delayedEmail);
    await send(currentEmail);
    const beforeRelease = await message(failure);
    held.resolve();
    const afterRelease = await message(success);
    assert.equal(await page.locator('#kindle-email').inputValue(), currentEmail);
    const submitted = Object.fromEntries(replies.map(({ email, http }) => [email, http]));
    assert.equal(replies.length, 2);
    assert.deepEqual(submitted, { [delayedEmail]: 200, [currentEmail]: 400 });
    console.log(JSON.stringify({ older: { email: delayedEmail, http: 200 }, latest: { email: currentEmail, http: 400 }, beforeRelease, afterRelease, displayedEmail: currentEmail }));
  } finally {
    held.resolve();
    await browser.close();
  }
}

module.exports = { checkForm };
