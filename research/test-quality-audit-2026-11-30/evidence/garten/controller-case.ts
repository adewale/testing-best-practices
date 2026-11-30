// Scratch addition to the pinned Garden.test.ts, using its controlled canvas and frame queue.
it('audit: destroy in a pause callback ends pending listener delivery', () => {
  const { garden, container } = makeGarden();
  const calls: string[] = [];
  garden.on('pause', () => {
    calls.push('first');
    garden.destroy();
  });
  garden.on('pause', () => calls.push('removed'));
  garden.play();
  garden.pause();
  expect(container.querySelector('canvas')).toBeNull();
  expect(calls).toEqual(['first']);
});
