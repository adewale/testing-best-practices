// Run the script served by the Worker. Only the DOM and fetch transport are doubles.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

async function observe() {
  const {page, empty, started, complete, partial} = JSON.parse(fs.readFileSync(0, 'utf8'));
  const match = page.match(/<script>([\s\S]*?)<\/script>/);
  assert.ok(match, 'the Worker emitted the dashboard script');
  const elements = new Map(Array.from(page.matchAll(/\bid=([\w-]+)/g), item => [`#${item[1]}`, {}]));
  const pill = {};
  elements.get('#status').querySelector = selector => {
    assert.equal(selector, 'span:last-child');
    return pill;
  };
  const document = {querySelector: selector => elements.get(selector)};
  const replies = [
    ['/timeline/demo-instance', empty],
    ['/demo/start', started],
    ['/timeline/demo-instance', complete],
    ['/timeline/demo-instance', partial],
  ];
  const fetch = async path => {
    const [expected, body] = replies.shift();
    assert.equal(path, expected);
    return {ok: true, json: async () => body};
  };
  vm.runInNewContext(match[1], {document, fetch});

  async function click(selector) {
    await elements.get(selector).onclick();
    return {
      steps: Number(elements.get('#steps').textContent),
      state: elements.get('#state').textContent,
      checkpoint: elements.get('#checkpoint').textContent,
      badge: pill.textContent,
    };
  }
  const beforeStart = await click('#refresh');
  const afterStart = await click('#start');
  const duringPartialData = await click('#refresh');
  assert.equal(replies.length, 0);
  assert.deepEqual(beforeStart, {steps: 0, state: 'complete', checkpoint: '—', badge: 'Complete'});
  assert.deepEqual(afterStart, {steps: 7, state: 'complete', checkpoint: 'final', badge: 'Complete'});
  assert.deepEqual(duringPartialData, {steps: 3, state: 'complete', checkpoint: 'validation:clean', badge: 'Complete'});
  console.log(JSON.stringify({beforeStart, afterStart, duringPartialData}, null, 2));
}

observe().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
