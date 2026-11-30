// Render the real phase page, intro and ruler in offline Chromium. This is a
// component harness; unrelated navigation and child views are outside the trial.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { createRequire } = require('node:module');
const source = path.resolve(__dirname, '../../../sources/atlas');
const deps = process.env.ATLAS_DEPS || '/tmp/atlas-assessment-hfe7tg/node_modules';
const fromDeps = createRequire(path.join(deps, '../package.json'));
const { chromium } = fromDeps('playwright');
const esbuild = fromDeps('esbuild');
const mode = process.argv[2] || 'baseline';
assert.ok(['baseline', 'control', 'grid-fault'].includes(mode));

const presentation = {
  PageShell: 'export default ({children}) => children;',
  SectionedCardList: 'export default () => null;',
  MarginNote: 'export default () => null;',
  ViewToggle: 'export default () => null; export const useViewMode = initial => [initial, () => {}];',
  useViewTransition: 'export const useViewTransitionNavigate = () => () => {};',
  useDocumentTitle: 'export const useDocumentTitle = () => {};',
};

async function main() {
  const bundle = await esbuild.build({
    stdin: {
      contents: "import React from 'react'; import {createRoot} from 'react-dom/client'; import Page from './src/pages/PhaseLandscape'; createRoot(document.getElementById('app')).render(React.createElement(Page));",
      resolveDir: source,
    },
    bundle: true, write: false, jsx: 'automatic', nodePaths: [deps],
    define: { 'process.env.NODE_ENV': '"production"' },
    plugins: [{
      name: 'page-harness',
      setup(build) {
        build.onResolve({ filter: /^\.\.\/(components|hooks)\// }, args => {
          const leaf = path.basename(args.path);
          if (Object.hasOwn(presentation, leaf)) return { namespace: 'stubs', path: leaf };
        });
        build.onLoad({ filter: /.*/, namespace: 'stubs' }, args => ({ contents: presentation[args.path] }));
        if (mode !== 'baseline') {
          build.onLoad({ filter: /PhaseLandscape\.tsx$/ }, args => {
            const body = fs.readFileSync(args.path, 'utf8');
            if (mode === 'grid-fault') {
              const call = 'phaseAtTemperature(tempK, el.meltingPoint, el.boilingPoint)';
              assert.ok(body.includes(call));
              return { loader: 'tsx', contents: body.replace(call, 'phaseAtTemperature(DEFAULT_TEMP, el.meltingPoint, el.boilingPoint)') };
            }
            const from = 'The remaining 105 elements are solid, the vast majority of which are metals.';
            assert.ok(body.includes(from));
            return { loader: 'tsx', contents: body.replace(from, 'In the chart 90 elements are solid and 15 have unknown phase.') };
          });
        }
      },
    }],
  });
  if (process.argv[3]) {
    fs.writeFileSync(process.argv[3], bundle.outputFiles[0].text);
    return;
  }
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_BIN || '/usr/bin/chromium', args: ['--disable-dev-shm-usage'] });
  try {
    const page = await browser.newPage({ offline: true, viewport: { width: 1280, height: 720 } });
    await page.setContent('<main id="app"></main>');
    await page.addScriptTag({ content: bundle.outputFiles[0].text });
    await page.getByRole('slider').waitFor();
    const temperature = await page.getByRole('slider').getAttribute('aria-valuenow');
    assert.equal(temperature, '273');
    const lines = await page.locator('#app svg').first().locator('text').allTextContents();
    const intro = lines.join(' ').replace(/\s+/g, ' ');
    const annotation = await page.getByText(/^\d+ solid · /).innerText();
    const data = JSON.parse(fs.readFileSync(path.join(source, 'data/generated/grid-elements.json'), 'utf8'));
    const missing = data.filter(e => e.meltingPoint === null && e.boilingPoint === null);
    console.log('trial', mode, 'chromium', browser.version(), 'temperature', temperature);
    console.log('intro:', intro);
    console.log('annotation:', annotation);
    console.log('elements with neither threshold:', missing.length, missing.map(e => e.symbol).join(','));
    function count(text, regex) {
      const match = regex.exec(text);
      assert.ok(match, 'expected a published count in ' + text);
      return Number(match[1]);
    }
    assert.equal(count(annotation, /(\d+) unknown/), missing.length);
    assert.equal(data.length, 118);
    assert.equal(count(intro, /(\d+) elements are solid/), count(annotation, /(\d+) solid/), 'the introductory solid count agrees with the displayed STP classification');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
