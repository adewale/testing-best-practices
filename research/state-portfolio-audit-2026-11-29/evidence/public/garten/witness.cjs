// Build the supplied checkout's public entry point and exercise it in Chromium.
// Requires esbuild and playwright on Node's module search path.
const path = require('node:path');
const esbuild = require('esbuild');
const { chromium } = require('playwright');

async function main() {
  const source = process.argv[2];
  if (!source) throw new Error('Usage: node witness.cjs /path/to/garten');
  const build = await esbuild.build({
    entryPoints: [path.resolve(source, 'src/index.ts')],
    platform: 'browser',
    bundle: true,
    format: 'iife',
    globalName: 'GartenLibrary',
    write: false,
  });
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_EXECUTABLE_PATH,
  });
  try {
    const page = await browser.newPage({
      reducedMotion: 'reduce',
      deviceScaleFactor: 1,
      offline: true,
    });
    await page.setContent('<main></main>');
    await page.addScriptTag({ content: build.outputFiles[0].text });
    const observations = await page.evaluate(async () => {
      const { Garten } = GartenLibrary;
      function makeGarden(options) {
        const container = document.createElement('div');
        container.style.cssText = 'position:relative;width:320px;height:180px';
        document.querySelector('main').append(container);
        const garden = new Garten({
          container,
          seed: 42,
          duration: 10,
          generations: 5,
          density: 'sparse',
          autoplay: false,
          respectReducedMotion: false,
          ...options,
        });
        return { garden, canvas: container.querySelector('canvas') };
      }
      function snapshot({ garden, canvas }) {
        // Sample above the ground stripe. Save the full bitmap transiently
        // for exact same-browser comparisons independently of this count.
        const { data } = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height - 12);
        let plantPixels = 0;
        for (let i = 3; i < data.length; i += 4) {
          if (data[i] !== 0) plantPixels++;
        }
        return {
          state: garden.getState(), progress: garden.getProgress(),
          elapsed: garden.getElapsedTime(), plantPixels, opacity: canvas.style.opacity,
          bitmap: canvas.toDataURL(),
        };
      }
      const manual = makeGarden({});
      manual.garden.seek(0);
      const beginning = snapshot(manual);
      manual.garden.seek(10);
      const manualEnd = snapshot(manual);
      manual.garden.setOptions({ opacity: 0.6 });
      const manualAfter = snapshot(manual);
      const reduced = makeGarden({ autoplay: true, respectReducedMotion: true });
      const staticEnd = snapshot(reduced);
      reduced.garden.setOptions({ opacity: 0.6 });
      const staticAfter = snapshot(reduced);

      const pixelChecks = {
        fullAndInitialFramesDiffer: beginning.bitmap !== manualEnd.bitmap,
        staticStartsAtFullFrame: staticEnd.bitmap === manualEnd.bitmap,
        manualPreservesFullFrame: manualAfter.bitmap === manualEnd.bitmap,
        staticPreservesFullFrame: staticAfter.bitmap === staticEnd.bitmap,
        staticEndsAtInitialFrame: staticAfter.bitmap === beginning.bitmap,
      };
      for (const record of [beginning, manualEnd, manualAfter, staticEnd, staticAfter]) {
        delete record.bitmap;
      }
      reduced.garden.destroy();
      manual.garden.destroy();

      async function seekOnFirstProgress(deferSeek) {
        let completeCallbacks = 0;
        let completeEvents = 0;
        const states = [];
        const { garden } = makeGarden({
          events: { onComplete: () => { completeCallbacks++; } },
        });
        garden.on('stateChange', ({ state }) => states.push(state));
        garden.on('complete', () => { completeEvents++; });
        let beforeEnd;
        try {
          await new Promise((resolve, reject) => {
            const deadline = setTimeout(() => reject(new Error('No first progress event')), 5000);
            garden.once('progress', ({ progress }) => {
              beforeEnd = progress >= 0 && progress < 1;
              if (deferSeek) queueMicrotask(() => garden.seek(10));
              else garden.seek(10);
              queueMicrotask(() => {
                clearTimeout(deadline);
                resolve();
              });
            });
            garden.play();
          });
          return {
            firstFrameBeforeEnd: beforeEnd, states, completeEvents, completeCallbacks,
            endState: garden.getState(), endProgress: garden.getProgress(),
          };
        } finally {
          garden.destroy();
        }
      }
      return {
        reducedMotion: {
          preference: matchMedia('(prefers-reduced-motion: reduce)').matches,
          beginning, manualEnd, manualAfter, staticEnd, staticAfter, pixelChecks,
        },
        completion: {
          deferredControl: await seekOnFirstProgress(true),
          synchronous: await seekOnFirstProgress(false),
        },
      };
    });
    const { reducedMotion, completion } = observations;
    const { pixelChecks } = reducedMotion;
    const once = (record) => (
      record.firstFrameBeforeEnd && record.endState === 'complete' && record.endProgress === 1 &&
      record.completeEvents === 1 && record.completeCallbacks === 1 &&
      record.states.join(',') === 'playing,complete'
    );
    const controls = {
      manualCompletion: reducedMotion.preference && reducedMotion.manualEnd.progress === 1 &&
        reducedMotion.manualEnd.plantPixels > 0 && pixelChecks.fullAndInitialFramesDiffer &&
        pixelChecks.staticStartsAtFullFrame && pixelChecks.manualPreservesFullFrame &&
        reducedMotion.manualAfter.opacity === '0.6' && reducedMotion.staticAfter.opacity === '0.6',
      deferredSeek: once(completion.deferredControl),
    };
    const contracts = {
      opacityPreservesTheStaticGarden: pixelChecks.staticPreservesFullFrame,
      oneCompletionForOneSynchronousSeek: once(completion.synchronous),
    };
    console.log(JSON.stringify({
      browser: browser.version(), esbuild: esbuild.version,
      playwright: require('playwright/package.json').version, observations, controls, contracts,
    }, null, 2));
    process.exitCode = !Object.values(controls).every(Boolean) ? 2 :
      Object.values(contracts).every(Boolean) ? 0 : 1;
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 2;
});
