// Scratch additions to the pinned EventEmitter.test.ts, using its two public emitter factories.
describe('audit: clearing listeners during an emission', () => {
  it.each(SIBLINGS)('%s keeps the current event when another event is cleared', (_name, make) => {
    const emitter = make();
    const calls: string[] = [];
    emitter.on('progress', () => {
      calls.push('first');
      emitter.removeAllListeners('play');
    });
    emitter.on('progress', () => calls.push('second'));
    emitter.on('play', () => calls.push('play'));
    emitter.emit('progress', 1);
    emitter.emit('play', 2);
    expect(calls).toEqual(['first', 'second']);
  });

  for (const scope of ['progress', 'all'] as const) {
    it.each(SIBLINGS)(`%s skips removed listeners after clearing ${scope}`, (_name, make) => {
      const emitter = make();
      const calls: string[] = [];
      emitter.on('progress', (value) => {
        calls.push(`first ${value}`);
        emitter.removeAllListeners(scope === 'all' ? undefined : 'progress');
        emitter.on('progress', (next) => calls.push(`fresh ${next}`));
      });
      emitter.on('progress', (value) => calls.push(`removed ${value}`));
      emitter.on('play', (value) => calls.push(`other ${value}`));
      emitter.emit('progress', 1);
      emitter.emit('progress', 2);
      emitter.emit('play', 3);
      const expected = scope === 'all' ? ['first 1', 'fresh 2'] : ['first 1', 'fresh 2', 'other 3'];
      expect(calls).toEqual(expected);
    });
  }
});
