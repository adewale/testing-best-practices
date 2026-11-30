// Node adapter for the three synchronous matchers used by rayner-catalog.test.js.
import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
export { test } from 'node:test';

registerHooks({
  resolve(specifier, context, nextResolve) {
    return specifier === 'bun:test'
      ? { url: import.meta.url, shortCircuit: true }
      : nextResolve(specifier, context);
  },
});

export function expect(actual) {
  return {
    toBe: expected => assert.strictEqual(actual, expected),
    toContain: expected => assert.ok(actual.includes(expected), `Missing ${expected}`),
    toMatch: expected => assert.match(actual, expected),
    not: {
      toBe: expected => assert.notStrictEqual(actual, expected),
      toContain: expected => assert.ok(!actual.includes(expected), `Unexpected ${expected}`),
    },
  };
}
