import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import register from '../../../sources/pi-comfort/extensions/export-to-browser.ts';

// A Pi host boundary and a successful opener. Both exports write their real HTML to disk.
async function exportBranch(t, command, messages) {
  const cwd = await mkdtemp(join(tmpdir(), 'pi-comfort-state-'));
  t.after(() => rm(cwd, { recursive: true, force: true }));
  const commands = new Map();
  const notices = [];
  register({
    registerCommand: (name, config) => commands.set(name, config.handler),
    exec: async () => ({ code: 0 }),
  });
  await commands.get(command)('audit.html', {
    cwd,
    hasUI: true,
    ui: { notify: (message, level) => notices.push({ message, level }) },
    waitForIdle: async () => {},
    sessionManager: {
      getSessionId: () => 'audit-session',
      getBranch: () => messages.map(message => ({ type: 'message', message })),
    },
  });
  assert.deepEqual(notices.map(notice => notice.level), ['info']);
  return readFile(join(cwd, 'audit.html'), 'utf8');
}

async function renderedResponse(t, markdown) {
  const html = await exportBranch(t, 'export-to-browser', [{ role: 'assistant', content: markdown }]);
  const article = html.match(/<article id="rendered" class="markdown">([\s\S]*?)<\/article>/);
  assert.ok(article);
  return article[1];
}

test('control: a three-backtick code block keeps a heading literal', async t => {
  const rendered = await renderedResponse(t, ['```markdown', '# Example', '```'].join('\n'));
  assert.equal(rendered, '<pre><code># Example</code></pre>');
});

test('a four-backtick block keeps the shorter example fences and heading literal', async t => {
  const markdown = ['````markdown', '```text', '# Example', '```', '````'].join('\n');
  const rendered = await renderedResponse(t, markdown);
  assert.equal(rendered, '<pre><code>```text\n# Example\n```</code></pre>');
});

const image = {
  type: 'image', mimeType: 'image/png',
  data: 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGNgYGAAAAAEAAH2FzhVAAAAAElFTkSuQmCC',
};

async function firstTurn(t, nextPrompt) {
  const html = await exportBranch(t, 'export-session-to-browser', [
    { role: 'user', content: 'Name a planet.' },
    { role: 'assistant', content: 'Saturn.' },
    { role: 'user', content: nextPrompt },
    { role: 'assistant', content: 'Image reply.' },
  ]);
  const panel = html.match(/<article class="turn-panel active" id="turn-1"[^>]*>([\s\S]*?)<\/article>/);
  assert.ok(panel);
  assert.match(panel[1], /<p>Saturn\.<\/p>/);
  return { body: panel[1], hasSecondPanel: html.includes('id="turn-2"') };
}

test('control: a captioned image gives its reply a separate panel', async t => {
  const turn = await firstTurn(t, [{ type: 'text', text: 'Describe this.' }, image]);
  assert.equal(turn.hasSecondPanel, true);
  assert.doesNotMatch(turn.body, /Image reply\./);
});

test('an image-only user message ends the preceding prompt’s ownership of replies', async t => {
  const turn = await firstTurn(t, [image]);
  t.diagnostic(`second panel present: ${turn.hasSecondPanel}`);
  assert.doesNotMatch(turn.body, /Image reply\./);
});
