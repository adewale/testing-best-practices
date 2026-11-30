import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import test from 'node:test';
import {gzipSync} from 'node:zlib';
import {pageSize} from './tools/lib/page-budget.ts';

// docs/REFERENCE.md, "Page". The cap values belong to the page contract.
const rawLimit = 1.5 * 2 ** 20;
const gzipLimit = 450 * 2 ** 10;
const header = '<!doctype html><title>Reading guide</title><p>';
const footer = '</p>';
const html = text => header + text + footer;

function compressedBoundaryPages() {
  const noise = Buffer.alloc(470_000);
  for (let index = 0; index < noise.length; index += 32) {
    createHash('sha256').update(String(index)).digest().copy(noise, index);
  }
  const encoded = noise.toString('base64');
  const compressedLength = count => gzipSync(html(encoded.slice(0, count))).byteLength;
  let low = 0;
  let high = encoded.length;
  while (low < high) {
    const mid = Math.floor((low + high) / 2);
    if (compressedLength(mid) < gzipLimit) low = mid + 1;
    else high = mid;
  }
  const pages = new Map();
  for (let count = low - 8; count <= low + 8; count++) {
    const size = compressedLength(count);
    if (size === gzipLimit || size === gzipLimit + 1) {
      pages.set(size, html(encoded.slice(0, count)));
    }
    if (pages.size === 2) break;
  }
  assert.equal(pages.size, 2, 'fixture must exercise both independently measured gzip sizes');
  return pages;
}
const compressedPages = compressedBoundaryPages();

for (const [name, page, metric, excess] of [
  ['accept the last raw byte', html('x'.repeat(rawLimit - header.length - footer.length)), 'raw', false],
  ['reject the next raw byte', html('x'.repeat(rawLimit - header.length - footer.length + 1)), 'raw', true],
  ['accept the last compressed byte', compressedPages.get(gzipLimit), 'gzip', false],
  ['reject the next compressed byte', compressedPages.get(gzipLimit + 1), 'gzip', true],
]) {
  test(name, () => {
    const bytes = Buffer.byteLength(page);
    const gzipBytes = gzipSync(page).byteLength;
    const limit = metric === 'raw' ? rawLimit : gzipLimit;
    assert.equal(metric === 'raw' ? bytes : gzipBytes, limit + Number(excess));
    assert.ok(metric === 'raw' ? gzipBytes < gzipLimit : bytes < rawLimit);
    console.log(name, {bytes, gzipBytes});
    if (excess) assert.throws(() => pageSize(page), /over its size budget/);
    else assert.deepEqual(pageSize(page), {bytes, gzipBytes});
  });
}
