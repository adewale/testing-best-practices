// Usage: node replay.cjs SOURCE_DIR LOCKED_NODE_MODULES PLAYWRIGHT_CORE [CHROMIUM]
// SOURCE_DIR is web2kindle at 1ffc9e48b3620ec3ef7d50169842369fdeec61c8.
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { setTimeout: delay } = require('node:timers/promises');
const { checkForm } = require('./form.cjs');

const [sourceArg, modulesArg, browserToolsArg, browserBin = '/usr/bin/chromium'] = process.argv.slice(2);
assert.ok(sourceArg && modulesArg && browserToolsArg, 'Pass the source, node_modules and playwright-core directories.');
const source = path.resolve(sourceArg);
const modules = path.resolve(modulesArg);
const { Miniflare, Response: LocalResponse } = require(path.join(modules, 'miniflare'));
const { chromium } = require(path.resolve(browserToolsArg));
const origin = 'http://worker.example.invalid';
const article = 'http://article.example.invalid/local-fixture';
const bytes = Buffer.from('%PDF-1.4\nlocal attachment\n%%EOF\n');

function build(scratch) {
  const checksums = {
    'src/index.ts': 'e4acf05ba3e93ff7d85ecf9f80a8d3a3e4c5858c928ead02e3f5e6ad0a84af39',
    'src/browser.ts': '5d4c5aae63d856057c3bef7a1eee89d818407dba7e78b0839627bc68d2c3c247',
    'src/workflow.ts': '2f881c7f567f2dbd1d68e38cf23fb16afe33c29c2fa14b94ee4f91afc00ac9ab',
    'src/email.ts': 'c65207b2ca537921666586594a8e8c9cc754a1f8e5ea695a8bb25951140cfd84',
    'package-lock.json': '923b690e4003a35a31f1fd579306390d14efe8192baba5ac77179d5ab1ddb415',
    'wrangler.json': '37a779744c504452a2bc1a5ee4e9051546340bc5aca3b9bfc638de01adc58d15',
    'public/index.html': '30ed68678858a3dd724203a653e4dd27531416fadbe81e7a57c5fe0f953cc439'
  };
  for (const [file, expected] of Object.entries(checksums)) {
    const hash = createHash('sha256').update(fs.readFileSync(path.join(source, file))).digest('hex');
    assert.equal(hash, expected, file);
  }
  const { packages } = require(path.join(source, 'package-lock.json'));
  for (const name of ['miniflare', 'workerd', 'wrangler', 'resend', 'typescript', 'zod', '@sindresorhus/slugify']) {
    assert.equal(require(path.join(modules, name, 'package.json')).version, packages['node_modules/' + name].version, name);
  }
  for (const file of ['src', 'public', 'package.json', 'package-lock.json', 'tsconfig.json', 'wrangler.json', 'worker-configuration.d.ts']) {
    fs.cpSync(path.join(source, file), path.join(scratch, file), { recursive: true });
  }
  fs.symlinkSync(modules, path.join(scratch, 'node_modules'), 'dir');
  const options = {
    cwd: scratch,
    env: {
      PATH: process.env.PATH,
      CI: 'true',
      WRANGLER_LOG_PATH: path.join(scratch, 'wrangler.log'),
      WRANGLER_SEND_METRICS: 'false',
      HTTPS_PROXY: 'http://127.0.0.1:1',
      HTTP_PROXY: 'http://127.0.0.1:1',
      NO_PROXY: 'localhost,127.0.0.1'
    }
  };
  execFileSync(process.execPath, [path.join(modules, 'typescript/bin/tsc'), '--noEmit'], options);
  execFileSync(process.execPath, [path.join(modules, 'wrangler/bin/wrangler.js'), 'deploy', '--dry-run', '--outdir', 'dist'], options);
  return fs.readFileSync(path.join(scratch, 'dist/index.js'), 'utf8');
}

// The observation route only reads engine status. All ordinary worker requests
// go through the build's original HTTP handler. Named exports are the original classes.
const observer = [
  "import app from './worker.mjs';",
  "export { Workflow, BrowserController } from './worker.mjs';",
  'export default { async fetch(request, env, ctx) {',
  '  const url = new URL(request.url);',
  "  if (url.pathname === '/audit-observe') {",
  "    const instance = await env.WORKFLOW.get(url.searchParams.get('id'));",
  '    return Response.json(await instance.status());',
  '  }',
  '  return app.fetch(request, env, ctx);',
  '} };'
].join('\n');

async function terminal(emulator, id) {
  for (let attempt = 0; attempt < 100; attempt++) {
    const response = await emulator.dispatchFetch(origin + '/audit-observe?id=' + encodeURIComponent(id));
    const result = await response.json();
    if (['complete', 'errored', 'terminated'].includes(result.status)) return result;
    await delay(50);
  }
  throw new Error('Local workflow did not reach a terminal state in five seconds');
}

async function main() {
  const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'web2kindle-replay-'));
  let emulator;
  try {
    const product = build(scratch);
    const providerCalls = [];
    emulator = new Miniflare({
      modules: [
        { type: 'ESModule', path: 'observe.mjs', contents: observer },
        { type: 'ESModule', path: 'worker.mjs', contents: product }
      ],
      host: '127.0.0.1',
      port: 0,
      compatibilityDate: '2025-01-24',
      compatibilityFlags: ['nodejs_compat'],
      kvNamespaces: ['ARTICLE_CACHE'],
      durableObjects: { BROWSER_CONTROLLER: 'BrowserController' },
      workflows: { WORKFLOW: { name: 'web2kindle-local', className: 'Workflow' } },
      bindings: { RESEND_KEY: 'synthetic', FROM_EMAIL: 'sender@example.invalid' },
      // This handler terminates every Worker outbound request in this process.
      outboundService: async request => {
        assert.equal(request.method, 'POST');
        assert.equal(new URL(request.url).pathname, '/emails');
        const body = await request.json();
        assert.equal(body.from, 'sender@example.invalid');
        assert.deepEqual(body.attachments[0].content.data, [...bytes]);
        const status = body.to === 'declined@example.invalid' ? 429 : 200;
        assert.ok(['declined@example.invalid', 'accepted@example.invalid'].includes(body.to));
        providerCalls.push({ recipient: body.to, http: status });
        const receipt = { id: 'local-acceptance-id' };
        const error = { name: 'rate_limit_exceeded', message: 'Synthetic rate limit' };
        return LocalResponse.json(status === 200 ? receipt : error, { status });
      }
    });
    const { ARTICLE_CACHE } = await emulator.getBindings();
    await ARTICLE_CACHE.put(article, bytes.toString('utf8'));
    const submit = body => emulator.dispatchFetch(origin + '/send', {
      method: 'POST', headers: { 'content-type': 'application/json' }, body
    });
    for (const email of ['accepted@example.invalid', 'declined@example.invalid']) {
      const response = await submit(JSON.stringify({ url: article, email }));
      assert.equal(response.status, 200);
      const initial = await response.json();
      const final = await terminal(emulator, initial.id);
      assert.equal(final.status, 'complete');
      const [cacheHit, sendStep] = final.__LOCAL_DEV_STEP_OUTPUTS;
      assert.equal(cacheHit, true);
      assert.equal(final.__LOCAL_DEV_STEP_OUTPUTS.length, 2);
      const control = email === 'accepted@example.invalid';
      const expected = control
        ? { data: { id: 'local-acceptance-id' }, error: null }
        : { data: null, error: { name: 'rate_limit_exceeded', message: 'Synthetic rate limit' } };
      assert.deepEqual(sendStep, expected);
      const calls = providerCalls.filter(call => call.recipient === email);
      assert.deepEqual(calls, [{ recipient: email, http: control ? 200 : 429 }]);
      console.log(JSON.stringify({ email, submissionHttp: response.status, providerHttp: calls[0].http, calls: calls.length, terminal: final.status, sendStep }));
    }
    await checkForm({ chromium, browserBin, origin, article, source, submit });
  } finally {
    if (emulator) await emulator.dispose();
    fs.rmSync(scratch, { recursive: true, force: true });
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
