// Reduced SMF reader for the three instrument tracks in this witness.
// It reads the public Blob, recognizes running status, and never uses the writer's tables.
import assert from 'node:assert/strict';
import { exportToMidi } from './src/audio/midiExport.ts';

function readTrack(bytes) {
  let pos = 0;
  let status = 0;
  const events = { name: '', programs: [], notes: [] };
  function variableLength() {
    let result = 0;
    let byte;
    do {
      assert(pos < bytes.length);
      byte = bytes[pos++];
      result = result * 128 + (byte & 127);
    } while (byte & 128);
    return result;
  }
  while (pos < bytes.length) {
    variableLength();
    if (bytes[pos] >= 128) status = bytes[pos++];
    if (status === 255) {
      const type = bytes[pos++];
      const length = variableLength();
      if (type === 3) events.name = bytes.toString('utf8', pos, pos + length);
      pos += length;
      continue;
    }
    assert(status >= 128 && status < 240, 'fixture contains an unexpected event');
    const kind = status >> 4;
    const channel = (status & 15) + 1;
    const first = bytes[pos++];
    if (kind === 12) events.programs.push([channel, first]);
    if (kind !== 12 && kind !== 13) {
      const second = bytes[pos++];
      if (kind === 9 && second > 0) events.notes.push([channel, first]);
    }
  }
  assert.equal(pos, bytes.length);
  return events;
}

function readFile(bytes) {
  assert.equal(bytes.toString('ascii', 0, 4), 'MThd');
  const result = [];
  let pos = 8 + bytes.readUInt32BE(4);
  while (pos < bytes.length) {
    assert.equal(bytes.toString('ascii', pos, pos + 4), 'MTrk');
    const next = pos + 8 + bytes.readUInt32BE(pos + 4);
    result.push(readTrack(bytes.subarray(pos + 8, next)));
    pos = next;
  }
  assert.equal(result.length, bytes.readUInt16BE(10));
  return result;
}

const input = ['synth:bass', 'synth:lead', 'clap'].map((sampleId, index) => ({
  id: String(index), name: sampleId, sampleId, stepCount: 16,
  steps: [true, ...Array(15).fill(false)], parameterLocks: Array(16).fill(null),
  muted: false, volume: 1, transpose: index,
}));
const mode = process.argv[2];
const ordered = mode === 'channels-reordered' ? [input[1], input[0], input[2]] : input;
const { blob } = exportToMidi({ tempo: 120, swing: 0, tracks: ordered });
const tracks = readFile(Buffer.from(await blob.arrayBuffer()));
console.log(JSON.stringify(tracks));
const byName = Object.fromEntries(tracks.map(track => [track.name, track]));
assert.deepEqual(Object.keys(byName).sort(), ['Tempo', 'clap', 'synth:bass', 'synth:lead']);
assert.deepEqual(byName.Tempo.notes, []);
if (mode === 'channels' || mode === 'channels-reordered') {
  // Status channels below are decoded to musician-facing 1..16. GM numbers are on-wire 0..127.
  const bass = byName['synth:bass'];
  const lead = byName['synth:lead'];
  assert.deepEqual(bass.notes.map(([, pitch]) => pitch), [60]);
  assert.deepEqual(lead.notes.map(([, pitch]) => pitch), [61]);
  const bassChannel = bass.notes[0][0];
  const leadChannel = lead.notes[0][0];
  assert.notEqual(bassChannel, leadChannel);
  assert(![bassChannel, leadChannel].includes(10));
  assert.deepEqual(bass.programs, [[bassChannel, 32]]);
  assert.deepEqual(lead.programs, [[leadChannel, 80]]);
} else if (mode === 'clap') {
  const clap = byName.clap;
  assert.deepEqual(clap.programs, []);
  assert.deepEqual(clap.notes, [[10, 39]]);
} else {
  throw Error('Expected channels or clap');
}
