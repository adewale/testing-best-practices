# adewale/keyboardia

A MIDI export from frozen main sends a synth's program change one channel above its notes. Bass notes went to channel 1 while the bass program went to channel 2, where the lead notes played. Separately, the clap mapping was correct on main, but changing it to snare escaped all 166 locally exercised MIDI checks. A literal kick expectation detected the corresponding kick fault.

Frozen default branch `main` at [`aa67598560f8`](https://github.com/adewale/keyboardia/tree/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a).

## Reviewed scope

The frozen tree contains 2,531 tracked blobs, including 324 paths containing .test. and 42 TypeScript Playwright specs under app/e2e. Selected the four MIDI-named unit files and one browser-download spec because a valid-looking download can assign a different instrument to its notes. Ran three unit files and examined the relevant assertions in the fourth. Traced the exported Blob through the UI-facing wrapper to the shared writer, and checked the documented GM contract, locked library conventions, CI selection, and browser handoff. Other instrument, network and UI owners were outside this sample.

**MIDI unit and file-fidelity tests** — From app, npm run test:unit selects the unit project via app/package.json:15. app/vitest.config.ts:90 includes the four MIDI test files. The Unit Tests job invokes that project at .github/workflows/ci.yml:155. The rotating-seed workflow runs this unit project separately.

Exact SHA and latest cached main run were both scheduled CI 46260459687 (November 29). Unit Tests job 141338692059 succeeded although the overall run was cancelled and Visual Tests (macOS) was cancelled. The rotating-unit job 137718195135 on the same SHA succeeded November 23 although its overall workflow 45182094013 failed. Locally, three selected native files passed 166 tests with the pinned default seed 24301. The fourth, midiExport.fidelity.test.ts, received source review only because the existing local runtime lacked midi-file.

**Browser Worker to downloaded file** — app/e2e/midi-export-download.spec.ts:61 clicks Export MIDI, captures a download and observes the real Worker reply. app/e2e/lane-identities.json:423 and app/e2e/lane-identities.json:652 enroll this case in the real-backend Chromium and WebKit lanes. .github/workflows/ci.yml:738 and .github/workflows/ci.yml:800 invoke those lanes.

The real-backend Chromium job 141338786986 and WebKit job 141338786945 succeeded in exact-SHA main run 46260459687. This audit inspected case enrollment and job conclusions. It did not execute a local browser or inspect an individual hosted test transcript.

## Findings and retained proof

### Synth program changes address the next MIDI channel

A synth track's General MIDI program change must address the same channel as its notes so a player selects the intended instrument. Bass and lead have distinct programs and assigned channels.

app/src/audio/midiExport.ts:25 wraps encodeMidi's bytes in the public Blob. app/src/shared/midi-core.ts:379 and app/src/shared/midi-core.ts:422 pass the same number to two different writer constructors. The locked midi-writer-js 3.1.1 at app/package-lock.json:6134 uses a zero-based status channel for ProgramChangeEvent and a one-based channel for NoteEvent. The independently decoded frozen file showed bass program [2,32] with note [1,60] and lead program [3,80] with note [2,61] (human-numbered channels). Changing only the program-event argument to channel - 1 paired both correctly, including after reversing the two input tracks. app/src/audio/midiExport.fidelity.test.ts:147 records the program channel, but its bass assertion at app/src/audio/midiExport.fidelity.test.ts:620 searches only for the program value. The mixed-channel assertion at app/src/audio/midiExport.fidelity.test.ts:586 checks membership.

Expected behavior comes from docs/MIDI-MAPPINGS.md:46 assigns each synth its own channel. docs/MIDI-MAPPINGS.md:54 and docs/MIDI-MAPPINGS.md:62 specify bass program 33 and lead 81, which encode as 32 and 80. docs/MIDI-MAPPINGS.md:137 describes the channel sequence. The expectation pairs events by the decoded channel and identifies the instrument by the track name.

Correct the writer adapter and the parallel example at specs/MIDI-EXPORT.md:380. In the existing decoded-file test, pair each named synth's program with its note-on channel and assert the documented program number. Keep the browser download and real Worker reply as independent delivery checks.

History comparison — related mechanism — Merged July PR #79 added a real browser/Worker MIDI download and inspected the MThd header. The current witness examines the same exported artifact more deeply by pairing program and note channels. The earlier check retains independent browser handoff proof. November 27 native checks substantiate transport callback wiring and Worker workload/seed repairs. A separate demo fixture accepted an out-of-scale note, which concerns pitch membership. Earlier PDA work reconstructed attachment export bytes. None of these three owners selected program-change and note-event channels for one MIDI track. The November 26 keyboardia-01 through keyboardia-04 covered Darwin CI cancellation, Worker command counts, sync-validator dispatch, and a discovery grader. The November 29 sections on queued edits and failed New/Remix operations concerned session ownership. None addressed the two MIDI writer channel conventions.

Evidence classification — witnessed, product behavior.

[app/src/audio/midiExport.fidelity.test.ts L147](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.fidelity.test.ts#L147) [app/src/audio/midiExport.fidelity.test.ts L620](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.fidelity.test.ts#L620) [app/src/audio/midiExport.fidelity.test.ts L586](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.fidelity.test.ts#L586) [app/src/shared/midi-core.ts L379](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/midi-core.ts#L379) [app/src/shared/midi-core.ts L422](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/midi-core.ts#L422) [app/src/audio/midiExport.ts L25](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.ts#L25) [app/package-lock.json L6134](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/package-lock.json#L6134) [docs/MIDI-MAPPINGS.md L46](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L46) [docs/MIDI-MAPPINGS.md L54](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L54) [docs/MIDI-MAPPINGS.md L62](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L62) [docs/MIDI-MAPPINGS.md L137](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L137)

### The clap pitch expectation changes with the production drum map

An exported hand clap must produce General MIDI note 39 on channel 10. Note 38 selects acoustic snare.

app/src/audio/midiExport.test.ts:112 draws its cases and expected values from DRUM_NOTE_MAP. The decoded-byte table at app/src/audio/midiExport.fidelity.test.ts:373 does the same, and its eight-drum comparison at app/src/audio/midiExport.fidelity.test.ts:812 derives the expected notes from that table. Changing only clap 39 to 38 at app/src/shared/midi-core.ts:66 made the public Blob contain [10,38] instead of [10,39]. All 166 executed checks passed; the independent clap assertion rejected it. Reordering the unchanged clap and tom declarations preserved [10,39] and passed. The fidelity file's expectation dependency was inspected directly.

Expected behavior comes from docs/MIDI-MAPPINGS.md:17 sets the channel, docs/MIDI-MAPPINGS.md:25 gives hand clap 39, and docs/MIDI-MAPPINGS.md:22 gives snare 38. These user-facing rows supply expected values independently of the implementation. Frozen main emitted the correct clap.

Use independently specified instrument IDs and literal GM pitches for the documented mappings in the existing file-fidelity test. Compare each named instrument with its decoded note and channel. The existing table iteration can still check that lookup and emission agree for additional aliases.

History comparison — related mechanism — A November 27 technical control changed a D-minor demo note from MIDI 62 to 63. All five demo tests accepted the wrong musical value because they checked its range. Both that case and the current clap case lack an independent musical expectation. They use different sources, with the drum-export test deriving its expectation from the production map. The earlier PR #40 additionally tested scheduler pitch against playable ranges. These are adjacent checks with different expected values. November 26 keyboardia-03 tested a source-spelling sync matcher and keyboardia-04 an omitted verification phase. Neither involved a MIDI expectation derived from the production mapping. The November 29 session-state sections did not cover percussion export.

Evidence classification — witnessed, missed fault.

[app/src/audio/midiExport.fidelity.test.ts L373](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.fidelity.test.ts#L373) [app/src/audio/midiExport.fidelity.test.ts L812](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.fidelity.test.ts#L812) [app/src/audio/midiExport.test.ts L112](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.test.ts#L112) [app/src/shared/midi-core.ts L66](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/midi-core.ts#L66) [docs/MIDI-MAPPINGS.md L17](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L17) [docs/MIDI-MAPPINGS.md L25](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L25) [docs/MIDI-MAPPINGS.md L22](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L22)

### The literal kick mapping and browser handoff protect different contracts

Case-insensitive kick lookup retains its documented pitch. The browser's Export MIDI button produces a downloadable file through the real Worker.

Changing only kick 36 to 38 produced one native failure at app/src/audio/midiExport.test.ts:128: expected 36, received 38 (165 passed). The browser case separately checks the filename and MThd header at app/e2e/midi-export-download.spec.ts:69 and the specific Worker and reply at app/e2e/midi-export-download.spec.ts:84. A binary-only unit test cannot exercise that UI/Worker/download connection.

Expected behavior comes from docs/MIDI-MAPPINGS.md:21 identifies kick as 36. app/e2e/midi-export-download.spec.ts:19 subscribes to the actual Worker's reply and app/e2e/midi-export-download.spec.ts:64 opens the download stream.

Retain the case-normalization example and browser handoff alongside the decoded mapping checks. A second browser matrix for General MIDI table rows is unnecessary.

History comparison — no finding — November 27 also demonstrated the value of real transport events. The kick literal is a separate keeper. The download handoff and header are retained positive proof from merged PR #79. November 26 retained tests concerned Worker persistence, browser tempo propagation, serialized saves and native sample decoding. This sample exercises a different public artifact and delivery path.

Evidence classification — retained, positive control.

[app/e2e/midi-export-download.spec.ts L19](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/e2e/midi-export-download.spec.ts#L19) [app/e2e/midi-export-download.spec.ts L64](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/e2e/midi-export-download.spec.ts#L64) [app/e2e/midi-export-download.spec.ts L69](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/e2e/midi-export-download.spec.ts#L69) [app/e2e/midi-export-download.spec.ts L84](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/e2e/midi-export-download.spec.ts#L84) [app/src/audio/midiExport.test.ts L128](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.test.ts#L128) [docs/MIDI-MAPPINGS.md L21](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md#L21)

## Executed checks

**Baseline** — Exit 0, 3 files and 166 tests passed under Node 24.22.3 and the locked Vitest 4.1.11. All source edits in subsequent checks are confined to the disposable copy.

```text
From the audit root run python3 evidence/public/keyboardia/replay.py. In its private app copy, [pinned-native] runs FC_SEED=24301 npm run test:unit -- --maxWorkers=1 src/audio/midiExport.test.ts src/audio/midiExport.dispatch.test.ts src/shared/midi-core.roundtrip.property.test.ts.
```

**Baseline** — The channel association assertion exited 1 on unmodified main. Bass and lead program channels were 2 and 3 while their notes were on 1 and 2. The independent clap assertion exited 0 with [10,39].

```text
python3 evidence/public/keyboardia/replay.py, [pinned-program-routing] and [pinned-drum]. Each runs node --import tsx read-midi.mjs with channels or clap against exportToMidi's Blob.
```

**Control** — Exit 0 on both. Bass program [1,32] and lead program [2,80] now match their respective note channels. The three native files still passed all 166 tests.

```text
python3 evidence/public/keyboardia/replay.py, [corrected-writer-adapter] and [corrected-native]. The one scratch edit passes channel - 1 to ProgramChangeEvent.
```

**Allowed** — Exit 0. Reversing the synth order on the corrected adapter assigned lead program 80 and its note to channel 1 and bass program 32 and its note to channel 2.

```text
python3 evidence/public/keyboardia/replay.py, [corrected-reordered-synths]: node --import tsx read-midi.mjs channels-reordered.
```

**Fault** — Native exit 0 with 166 passed. The independent file check exited 1 because it received channel 10 note 38 instead of 39.

```text
python3 evidence/public/keyboardia/replay.py, [wrong-clap-native] and [wrong-clap-file]. Restore pinned source, then change clap 39 to 38 and run the same three native files and node --import tsx read-midi.mjs clap.
```

**Allowed** — Both exited 0. All 166 native tests passed and the public file still contained channel 10 note 39.

```text
python3 evidence/public/keyboardia/replay.py, [equivalent-clap-native] and [equivalent-clap-file]. Restore pinned source and reverse the clap/tom map declaration order.
```

**Fault** — Exit 1. The literal KICK expectation at app/src/audio/midiExport.test.ts:128 reported expected 36, received 38, with 1 failed and 165 passed.

```text
python3 evidence/public/keyboardia/replay.py, [wrong-kick-native]. Restore pinned source and change kick 36 to 38; run the identical three-file native selection.
```

## Invariant owner and independent checks

encodeMidi assigns each instrument's human-numbered channel at app/src/shared/midi-core.ts:371. Make that assignment the input to a single writer adapter which supplies the library-specific channel representation for each event constructor. The download Worker and synchronous wrapper already share this encoder. Keep a decoded-byte assertion across the library boundary, the independent GM mapping examples and the browser handoff. The drum table can own lookup data; it cannot independently attest its own pitches.

## Proposed pull requests

### Create · Route MIDI programs to their notes and verify documented percussion pitches

The shared MIDI exporter owns both fixes. Accept decoded exports with bass and lead in either input order, programs 32 and 80 paired with their notes, and hand clap 39 on channel 10. The pinned emitter must expose the channel regression, and the one-row clap-to-snare change must fail the revised fidelity test. Preserve the case-insensitive kick assertion and browser Worker/download test.

All ten open PR heads and path lists were verified and complete. #87 changes docs/MIDI-MAPPINGS.md and specs/MIDI-EXPORT.md as part of envelope-v2 authoring, but its 113 paths exclude the MIDI encoder and its tests. Coordinate the small shared spec edit. #127's piano-roll work and #134's sync and sample-waiver checks have no MIDI export paths.

## Limits

- The existing cached app runtime contained the locked writer, Vitest, Vite, fast-check and tsx but lacked midi-file 1.2.4. The fourth, file-fidelity unit suite was inspected and has a successful enclosing exact-SHA CI job; it was not locally replayed under the faults. The independent Blob reader consumes the events used by this fixture and does not implement the full SMF format.
- Local execution did not launch a browser, import the file in a DAW, run the full unit suite or test Worker networking. The reproduced program/channel mismatch is an observation of the downloadable file bytes.

## Tooling observation

A neighbouring constant is a useful calibration control for production-derived tables. The same wrong-note change escaped the clap cases but failed the literal kick case through exactly the same native command. Pairing program and note events by decoded channel also exposed a defect that assertions about their separate presence missed.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [AGENTS.md](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/AGENTS.md) | `08488c4b05919334766e5fac29efe5831701e733` |
| [.github/workflows/ci.yml](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/.github/workflows/ci.yml) | `444c6280c42f7a09c7c74eafbac83902b0512166` |
| [.github/workflows/property-seed.yml](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/.github/workflows/property-seed.yml) | `ce7dcb03b3c0502ed9d1be434afc102411559d1c` |
| [app/package.json](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/package.json) | `8824ad49e21afd50c0f7136a687a4e6e305ec180` |
| [app/package-lock.json](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/package-lock.json) | `bc746140217ee916150dedffe267d8c181f79ac5` |
| [app/vitest.config.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/vitest.config.ts) | `3ce371e903be3ca199ac345bb0ad5887790e6af7` |
| [app/src/test/setup-fast-check.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/test/setup-fast-check.ts) | `284664b246588bc90ae48767beda433931bb590f` |
| [app/src/test/fast-check-seed.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/test/fast-check-seed.ts) | `425097de3db09fc65cbb38ad46e85c5df29b4942` |
| [app/src/shared/constants.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/constants.ts) | `6ab2d9d87079e119ea811d7d9830f638ec2dce09` |
| [app/src/shared/pattern-expansion.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/pattern-expansion.ts) | `32abb69f99c4dfa8ebc58dcf78433d8fa239bcf8` |
| [app/src/shared/instrument-classification.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/instrument-classification.ts) | `066563963f8f4afdadd93fa5b94b73767c169b44` |
| [app/src/shared/instrument-classification.test.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/instrument-classification.test.ts) | `6fcbf439fdae1f0a97b5f1c473837c362dfb0a75` |
| [app/src/shared/midi-core.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/midi-core.ts) | `528a37fe551cbfabddb87c38be3c1ddba92af7b2` |
| [app/src/shared/midi-core.roundtrip.property.test.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/shared/midi-core.roundtrip.property.test.ts) | `ea4e9b7eb79940a93c20b20798952b4d155e585c` |
| [app/src/audio/midiExport.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.ts) | `f52dd6b21207e775648f598f06ba7953cad9e9e4` |
| [app/src/audio/midiExport.types.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.types.ts) | `9a523f125c80cbacfb0f734e32cd58b4d5f1ddd3` |
| [app/src/audio/midiExport.worker.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.worker.ts) | `91ea8c33e2b58fa830e155033f27d2b2bf65ac46` |
| [app/src/audio/midiExport.test.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.test.ts) | `543fd9ce71651e1249b66e8979aa73b7292acd6e` |
| [app/src/audio/midiExport.fidelity.test.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.fidelity.test.ts) | `94009818e98463703113342d0a3ea87587f7e9ae` |
| [app/src/audio/midiExport.dispatch.test.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/src/audio/midiExport.dispatch.test.ts) | `54d616a21072d20a74096314f4ed76be33104cba` |
| [app/e2e/midi-export-download.spec.ts](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/e2e/midi-export-download.spec.ts) | `46eb0b24853c13f5cc8466468bd40ca2448b92ab` |
| [app/e2e/lane-identities.json](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/e2e/lane-identities.json) | `e3c07c7bb41e50f35179d637a510865140c6cded` |
| [app/e2e/lane-contracts.json](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/app/e2e/lane-contracts.json) | `4258f36e7bdd093028e83e1d9bead9b8682baed4` |
| [docs/MIDI-MAPPINGS.md](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/docs/MIDI-MAPPINGS.md) | `f3f2bcb4564578838d82523eaca07109dd78e8f3` |
| [specs/MIDI-EXPORT.md](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/specs/MIDI-EXPORT.md) | `c0eadb610e7ce1c7ddafc1d18c760f87c4ea2498` |
| [specs/TESTING.md](https://github.com/adewale/keyboardia/blob/aa67598560f8eaf2509a3ad4bc73edee2f8bea8a/specs/TESTING.md) | `a2f91459f1acb489843faae520f751fd57feaf21` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [historical-pr79.json](../evidence/keyboardia/historical-pr79.json) | `5977a7afdfa032db6602f6bfb01695bb722d49e10790d39dc3b6432e392f4ccf` |
| [midi-results.txt](../evidence/keyboardia/midi-results.txt) | `1a2c7c2d5b523d7186414ad4ca47b99d856ee0e8f61bdfa22989c7aa7a98bdd8` |
| [read-midi.mjs](../evidence/keyboardia/read-midi.mjs) | `b19c33fafbad7882f5f44f9cb97b0c166624173649f1ca90a94979f62dff689f` |
| [replay.py](../evidence/keyboardia/replay.py) | `dd0df31602a9e56f6945b5a2963c8fec2a5498a1ed87af703977a34e82618c74` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [CI](https://github.com/adewale/keyboardia/actions/runs/46260459687) | schedule | cancelled |
| [github_actions in / for actions/checkout, actions/setup-node, actions/cache, actions/upload-artifact, astral-sh/setup-uv, actions/download-artifact - Update #1732134897](https://github.com/adewale/keyboardia/actions/runs/45781484196) | dynamic | success |
| [github_actions in /. - Update #1732134802](https://github.com/adewale/keyboardia/actions/runs/45781480205) | dynamic | success |
| [Property Seed Diversity](https://github.com/adewale/keyboardia/actions/runs/45182094013) | schedule | failure |
| [CI](https://github.com/adewale/keyboardia/actions/runs/45018066984) | schedule | cancelled |
| [github_actions in / for actions/checkout, actions/setup-node, actions/cache, actions/upload-artifact, astral-sh/setup-uv, actions/download-artifact - Update #1716084251](https://github.com/adewale/keyboardia/actions/runs/44485926670) | dynamic | success |
| [github_actions in /. - Update #1716084153](https://github.com/adewale/keyboardia/actions/runs/44485922362) | dynamic | success |
| [Property Seed Diversity](https://github.com/adewale/keyboardia/actions/runs/43860569734) | schedule | success |
| [CI](https://github.com/adewale/keyboardia/actions/runs/43707199035) | schedule | cancelled |
| [Action pinning](https://github.com/adewale/keyboardia/actions/runs/43576151197) | push | success |
| [CI](https://github.com/adewale/keyboardia/actions/runs/43576151340) | push | cancelled |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#79 Refactor runtime boundaries around Worker and browser adapters](https://github.com/adewale/keyboardia/pull/79) | `app/e2e/midi-export-download.spec.ts` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#127 feat: piano roll editor dock, with spec, mocks and a first implementation](https://github.com/adewale/keyboardia/pull/127) | 122 |
| [#130 Retire full-app identity freezes and preserve historical Stack B evidence](https://github.com/adewale/keyboardia/pull/130) | 10 |
| [#133 chore(deps): bump the github-actions group across 1 directory with 6 updates](https://github.com/adewale/keyboardia/pull/133) | 5 |
| [#134 Execute sync contracts and revalidate sample waivers by behavior](https://github.com/adewale/keyboardia/pull/134) | 10 |
| [#87 Add envelope v2 authoring: UI, MCP, notation, and verification](https://github.com/adewale/keyboardia/pull/87) | 113 |
| [#102 audio: improve generated voices with objective quality gates](https://github.com/adewale/keyboardia/pull/102) | 35 |
| [#58 Record the two glyphs #62 left undecided](https://github.com/adewale/keyboardia/pull/58) | 2 |
| [#85 Replace the drag-handle glyph with Lucide GripVertical](https://github.com/adewale/keyboardia/pull/85) | 5 |
| [#84 Add an executable Sonnet v11 evaluation handoff](https://github.com/adewale/keyboardia/pull/84) | 2 |
| [#61 Add design specs for Pattern & Song v4 and evolution roadmap](https://github.com/adewale/keyboardia/pull/61) | 10 |
