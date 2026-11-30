import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const source = process.argv[2] ?? fileURLToPath(new URL('../../../sources/rayner/', import.meta.url));
const sourceUrl = path => pathToFileURL(resolve(source, path)).href;
const {Scene} = await import(sourceUrl('src/scene.ts'));
const {loadProject} = await import(sourceUrl('explain/project.ts'));
const names = ['reading', 'summary'];

async function measure(mode) {
  let observedScene;
  let firstError;
  class Measurement extends Scene {
    static meta = {id: 'measurement'};
    state = {count: 0};

    async construct() {
      observedScene = this;
      this.addJson(() => ({quantity: 7}));
      await this.step('reading');
      this.state.count = 1;
      this.record('sample', {value: 7});
      await this.wait(0.1);

      const removeOtherReading = this.addJson(() => ({quantity: mode === 'clean' ? 7 : 8}));
      try {
        await this.step('summary');
      } catch (error) {
        if (mode !== 'recover') throw error;
        assert.match(error.message, /two parts write the key "quantity" with different values/);
        firstError = {message: error.message, current: this.currentStep.path, endFrame: this.currentStep.frame1};
        removeOtherReading();
        await this.step('summary');
      }
      await this.wait(0.1);
    }
  }
  const project = await loadProject(Measurement, import.meta.dirname);
  const trace = project.scenario().trace;
  return {
    completed: observedScene.steps.filter(step => step.t1 !== null).map(step => step.path),
    traced: trace.steps.map(step => step.step),
    samples: trace.steps.flatMap(step => step.evidence ?? []),
    frameSpans: trace.steps.map(step => [step.frame0, step.frame1]),
    firstError
  };
}

const clean = await measure('clean');
assert.deepEqual(clean.completed, names);
assert.deepEqual(clean.traced, names);
assert.deepEqual(clean.samples, [{kind: 'sample', value: 7}]);
console.log('clean', JSON.stringify(clean));
await assert.rejects(measure('propagate'), /two parts write the key "quantity" with different values/);
console.log('uncaught disagreement rejected');
const recovered = await measure('recover');
assert.deepEqual(recovered.completed, names);
console.log('recovered', JSON.stringify(recovered));
assert.deepEqual(recovered.traced, recovered.completed, 'every completed step must occur in the returned trace');
