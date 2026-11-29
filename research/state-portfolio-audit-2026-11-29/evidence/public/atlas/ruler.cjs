const assert = require('node:assert/strict');
const path = require('node:path');
const { createRequire } = require('node:module');

const source = path.resolve(process.argv[2] || path.join(__dirname, '../../../sources/atlas'));
const deps = process.env.ATLAS_DEPS || '/tmp/atlas-assessment-hfe7tg/node_modules';
const dependency = createRequire(path.join(deps, '../package.json'));
const { chromium } = dependency('playwright');
const esbuild = dependency('esbuild');

async function bundlePage() {
  const built = await esbuild.build({
    stdin: {
      contents: [
        'import React from "react";',
        'import { createRoot } from "react-dom/client";',
        'import PhaseLandscape from "./src/pages/PhaseLandscape";',
        'createRoot(document.querySelector("#root")).render(React.createElement(PhaseLandscape));',
      ].join('\n'),
      resolveDir: source,
    },
    jsx: 'automatic', nodePaths: [deps], bundle: true, write: false,
    define: { 'process.env.NODE_ENV': '"production"' },
    plugins: [{
      name: 'presentation-boundaries',
      setup(build) {
        build.onResolve({ filter: /^\.\.\/(components|hooks)\// }, args => ({
          path: args.path.split('/').pop(), namespace: 'presentation',
        }));
        build.onLoad({ filter: /.*/, namespace: 'presentation' }, ({ path: name }) => {
          const stubs = {
            PageShell: 'export default function Shell({children}) { return children; }',
            useViewTransition: 'export const useViewTransitionNavigate = () => () => {};',
            useIsMobile: 'export const useIsMobile = () => false;',
            useDocumentTitle: 'export const useDocumentTitle = () => {};',
            ViewToggle: 'export const useViewMode = choice => [choice, () => {}]; export default () => null;',
          };
          return { contents: stubs[name] || 'export default () => null;' };
        });
      },
    }],
  });
  return built.outputFiles[0].text;
}

async function run() {
  const script = await bundlePage();
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_BIN || '/usr/bin/chromium',
    args: ['--disable-dev-shm-usage'],
  });
  try {
    const page = await browser.newPage({ viewport: { width: 1200, height: 700 }, offline: true });
    await page.setContent('<div id="root"></div>');
    await page.addScriptTag({ content: script });
    const ruler = page.getByRole('slider');
    await ruler.waitFor();
    const read = async () => Number(await ruler.getAttribute('aria-valuenow'));
    const box = await ruler.boundingBox();
    const ticks = ruler.locator('g > rect');
    const iron = await ticks.nth(1).boundingBox();
    const startX = iron.x + iron.width / 2;
    const tickY = iron.y + iron.height / 2;
    const endX = box.x + box.width * 0.8;
    const endY = box.y + box.height / 2;
    const observed = { initial: await read() };
    await page.mouse.click(startX, tickY);
    observed.landmarkClick = await read();

    await page.mouse.move(startX, endY);
    await page.mouse.down();
    await page.mouse.move(endX, endY, { steps: 8 });
    observed.ordinaryDragBeforeRelease = await read();
    await page.mouse.up();
    observed.ordinaryDragAfterRelease = await read();

    await ruler.evaluate(svg => {
      window.terminalEvents = [];
      for (const type of ['pointerup', 'click']) {
        svg.addEventListener(type, event => {
          window.terminalEvents.push({
            type, target: event.target.localName,
            hitAtRelease: document.elementFromPoint(event.clientX, event.clientY).localName,
          });
        }, { capture: true });
      }
    });
    await page.mouse.move(startX, tickY);
    await page.mouse.down();
    await page.mouse.move(endX, endY, { steps: 8 });
    observed.landmarkDragBeforeRelease = await read();
    await page.mouse.up();
    observed.landmarkDragAfterRelease = await read();
    observed.visibleAfterRelease = await page.getByTestId('temp-display').innerText();
    observed.terminalEvents = await page.evaluate(() => window.terminalEvents);
    console.log(JSON.stringify(observed, null, 2));
    assert.equal(observed.initial, 273);
    assert.equal(observed.landmarkClick, 1811);
    assert.equal(observed.ordinaryDragBeforeRelease, 4800);
    assert.equal(observed.ordinaryDragAfterRelease, 4800);
    assert.equal(observed.landmarkDragBeforeRelease, 4800);
    assert.equal(observed.landmarkDragAfterRelease, 4800, 'releasing the completed drag preserves the selected temperature');
  } finally {
    await browser.close();
  }
}

run().catch(error => { console.error(error); process.exitCode = 1; });
