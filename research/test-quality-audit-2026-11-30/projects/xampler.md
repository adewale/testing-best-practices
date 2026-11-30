# adewale/xampler

Xampler corrupts valid UTF-8 text when an R2 chunk ends inside a character. The same JSONL object produced the title ‘café’ in one chunk and ‘caf��’ in two. Both streams preserved every raw byte, and both selected repository tests passed on the pinned source. An incremental decoder restored the exact records in a disposable copy.

Frozen default branch `main` at [`a3586eb1ae68`](https://github.com/adewale/xampler/tree/a3586eb1ae68ef53de43b3557c53efa7d3e7b349).

## Reviewed scope

The frozen tree contains 306 blobs and 17 tests/test_*.py modules. The sample follows a single R2 stream from raw bytes through ByteStream and JsonlReader to the HVSC catalog caller, where incorrect text can become a database field. Read the streaming test and relevant sections of the R2 unit tests, API references, two consuming examples and local Worker verifier. The D1/KV unit file and KV reference were inspected when selecting the owner. Executed two R2 pytest cases and a separate public-API witness.

**Repository pytest and hosted checks** — CI runs on main pushes and PRs. The checks job installs Python 3.13 and invokes uv run pytest -q at .github/workflows/ci.yml:40. The local selection was tests/test_r2_streaming.py::test_r2_byte_stream_helper and tests/test_r2_pythonic.py::test_bytes_round_trip_delete_and_missing.

The latest main CI run, 42038174589 on November 5, used the exact frozen SHA. Job 127281679998 succeeded. The retained job log records 82 passed in 2.92s. Later runs on this SHA were dependency automation. The fresh local selection passed both tests under CPython 3.13.5. https://github.com/adewale/xampler/actions/runs/42038174589/job/127281679998

**R2-to-JSONL API witness** — evidence/public/xampler/replay.py feeds the repository's FakeR2Object and FakeBucket into R2Bucket.byte_stream, consumes iter_bytes, iter_text and iter_lines on fresh streams, and collects JsonlReader.records. Each representation is checked against the supplied literal.

The pinned code produced two different first titles for identical wire bytes. The scratch repair preserved the expected title, the second record and end-of-stream replacement. The observed exits and returned values are in results.json.

**Manual Worker runtime verifier** — python scripts/verify_examples.py examples/storage-data/r2-object-storage compares the downloaded JPEG with its fixture at scripts/verify_examples.py:72 and :754. The Gutenberg example selects route markers and aggregate outcomes at scripts/verify_examples.py:294.

Inspected only. The hosted checks workflow does not invoke this command. No local Worker, account or provider run is claimed.

## Findings and retained proof

### A transport chunk boundary changes a valid JSONL field

Streaming valid UTF-8 JSONL yields the original field values regardless of where the transport divides the bytes.

xampler/streaming.py:25 decodes each chunk separately with replacement. iter_lines at xampler/streaming.py:29 and JsonlReader.records at xampler/streaming.py:68 pass the changed text through. One 35-byte chunk yielded café and Tokyo. Dividing those same bytes into 14 and 21 split the two bytes of é. The native wrapper preserved all 35 bytes, but the first parsed title became caf��. The second stayed Tokyo. The independent records assertion exited 1, while both repository byte tests passed. The identical split witness exited 0 with an incremental decoder in a scratch copy.

Expected behavior comes from docs/data/streaming-api.md:23 composes object bytes, text lines and JSONL records. The Gutenberg producer slices encoded text by byte offset at examples/streaming/gutenberg-stream-composition/src/entry.py:48. The HVSC importer streams R2 through JsonlReader and passes each parsed record into save_track at examples/full-apps/hvsc-ai-data-search/src/entry.py:369. The fixture supplies two literal expected titles independently of the decoder.

Repair ByteStream.iter_text and add a focused assertion on emitted text or parsed field values across the two partitions. Retain the raw-byte oracle and the configured replacement behavior for genuinely incomplete input at EOF.

History comparison — unmatched in reviewed history. The November 23 catalogue records PR #3 folded into #2 for D1/KV, CLI and other fixture or verifier repairs. November 26 xampler-01 through xampler-04 cover provider errors, R2 pagination, D1 SQL splitting and CLI child plans. November 29 examined workflow timeline and completion state. None assessed decoding a character across stream chunks.

Evidence classification — witnessed, product behavior, missed fault.

[examples/streaming/gutenberg-stream-composition/src/entry.py L48](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/examples/streaming/gutenberg-stream-composition/src/entry.py#L48) [examples/full-apps/hvsc-ai-data-search/src/entry.py L369](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/examples/full-apps/hvsc-ai-data-search/src/entry.py#L369) [docs/data/streaming-api.md L23](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/docs/data/streaming-api.md#L23) [xampler/streaming.py L25](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/xampler/streaming.py#L25) [xampler/streaming.py L29](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/xampler/streaming.py#L29) [xampler/streaming.py L68](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/xampler/streaming.py#L68)

### The raw R2 stream test catches lost bytes

The streaming helper delivers the source bytes in order. The buffered read and the manual HTTP download have their own observable results.

tests/test_r2_streaming.py:37 traverses R2Bucket.byte_stream and checks the yielded byte chunks. On a scratch edit that dropped the final byte of each chunk, it reported [b'', b'b'] against [b'a', b'bc'] at line 39 and exited 1. The buffered round-trip and deletion test at tests/test_r2_pythonic.py:123 still passed. Both selected tests passed with the scratch decoder repair.

Expected behavior comes from docs/api/reference/r2.md:83 documents streaming large objects. The fixture supplies b'a' and b'bc' at tests/test_r2_streaming.py:29. The manual verifier independently uses the uploaded JPEG as expected download bytes at scripts/verify_examples.py:64.

Retain the streaming assertion and independent buffered and HTTP checks. Put the decoded-text regression at the stream-to-record boundary.

History comparison — no finding. The November 26 xampler-02 concerned a pagination double. That audit explicitly retained single-object byte checks. This fresh trial demonstrates the streaming assertion catches truncation and adds no separate repair for it.

Evidence classification — witnessed, positive control.

[tests/test_r2_streaming.py L29](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/tests/test_r2_streaming.py#L29) [tests/test_r2_streaming.py L37](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/tests/test_r2_streaming.py#L37) [scripts/verify_examples.py L64](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/scripts/verify_examples.py#L64) [tests/test_r2_pythonic.py L123](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/tests/test_r2_pythonic.py#L123) [docs/api/reference/r2.md L83](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/docs/api/reference/r2.md#L83)

## Executed checks

**Baseline** — The two repository pytest cases exited 0. The unsplit public-API witness exited 0 and returned exactly café and Tokyo from 35 bytes.

```text
/usr/bin/python3.13 -B evidence/public/xampler/replay.py from the audit root, results pinned/pytest and pinned/whole
```

**Allowed** — The same wire bytes split inside é produced caf�� and Tokyo. Byte equality held and the parsed-field assertion exited 1.

```text
/usr/bin/python3.13 -B evidence/public/xampler/replay.py from the audit root, result pinned/split
```

**Fault** — One byte removed from the end of each yielded chunk. The streaming assertion failed on the literal byte values. The buffered test passed. Pytest exited 1.

```text
/usr/bin/python3.13 -B evidence/public/xampler/replay.py from the audit root, result truncated-bytes/pytest
```

**Control** — The scratch incremental decoder passed both selected tests, both partitions and the end-of-stream replacement check. All five named subprocesses, including pinned/incomplete-eof, exited 0. The replay driver exited 0 after checking the expected failure set.

```text
/usr/bin/python3.13 -B evidence/public/xampler/replay.py from the audit root, results incremental-decoder/* and pinned/incomplete-eof
```

## Invariant owner and independent checks

ByteStream.iter_text owns the encoding choice and receives every ordered chunk. One incremental decoder per consumption can retain partial character state and flush it once at EOF, without buffering the whole object. R2/HTTP byte integrity and JSONL field values still need independent boundary checks.

## Proposed pull requests

### Create · Preserve UTF-8 characters across ByteStream chunks

Change the decoder owner and add the two-partition JSONL regression with expected literal field values. Acceptance includes byte-for-byte raw streaming, both titles in order, and replacement of a genuinely incomplete final sequence. The local repair control exercises all three.

The only frozen open PR was #5. Its verified head b12304a32a0932254267afd01789326e12efb54b changes three GitHub Action versions in .github/workflows/ci.yml. Its complete one-file diff excludes the decoder and tests.

## Limits

- Local execution used the repository's Python R2 double with cached test dependencies and cfboundary 0.1.11. It observed actual library output before persistence. Deployed R2 chunking, Workers FFI and a D1 write were outside the witness.
- The remaining pytest cases, live examples, static checks and remote verifier were not rerun locally. The 82-test result is a hosted receipt for this SHA.
- The decoder witness covers UTF-8 with one split character and an incomplete final sequence. It does not quantify the frequency of that partition in production or verify every supported encoding.

## Tooling observation

For a stream-to-record audit, replaying the same serialized item under two chunk partitions can expose corruption that survives an exact raw-byte comparison. Check an actual parsed field as well as byte equality.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/ci.yml](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/.github/workflows/ci.yml) | `421238c9f80f3921ff1a6cf1472d4b25a19d13a7` |
| [pyproject.toml](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/pyproject.toml) | `d5d3d604c65b7752a7370b3a278c5f918b4e9606` |
| [uv.lock](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/uv.lock) | `fc579a92200e9b799f16d67101c7a76da8651a5a` |
| [tests/conftest.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/tests/conftest.py) | `aed982aab05395b62660d8b2bc53179eac4f511a` |
| [tests/test_d1_kv.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/tests/test_d1_kv.py) | `5f0bd669c00630e82c56094148cd2e70d4a58ff5` |
| [tests/test_r2_pythonic.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/tests/test_r2_pythonic.py) | `3c50aa763c89a33ceb9d9e809c263d3b654b2876` |
| [tests/test_r2_streaming.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/tests/test_r2_streaming.py) | `44219f83c110f00bccae9b7b522cac5ac7f7d323` |
| [xampler/__init__.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/xampler/__init__.py) | `56d1b9ff0c91e91d6513ccc953b1526a9fb1f71f` |
| [xampler/kv.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/xampler/kv.py) | `dfcaba8f0251e8bdc2e15a041456dd926b1ec2e8` |
| [xampler/r2.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/xampler/r2.py) | `0a1a613ecc37a28e945c8a2a2fbc3edf5256c703` |
| [xampler/streaming.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/xampler/streaming.py) | `7df5fe27796e3cf4306fb705873fa89293fb0ef8` |
| [docs/api/reference/kv.md](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/docs/api/reference/kv.md) | `eed909fbb1ce5c9aa0966b751a1c675c969d1c27` |
| [docs/api/reference/r2.md](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/docs/api/reference/r2.md) | `346cb48fa00ec75cb08ce1d991f646449ccc147d` |
| [docs/data/streaming-api.md](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/docs/data/streaming-api.md) | `e221a511ac6fb045473edf6e623c00d5168d8f8c` |
| [examples/streaming/gutenberg-stream-composition/src/entry.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/examples/streaming/gutenberg-stream-composition/src/entry.py) | `b2a29a6be38be7f8ac966c3cd8a62d1d289349f6` |
| [examples/full-apps/hvsc-ai-data-search/src/entry.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/examples/full-apps/hvsc-ai-data-search/src/entry.py) | `2e72cf9533988326abfc538901f665b5e3635d64` |
| [scripts/verify_examples.py](https://github.com/adewale/xampler/blob/a3586eb1ae68ef53de43b3557c53efa7d3e7b349/scripts/verify_examples.py) | `adbfa6e39b7269736fe26f171cf20c51a85692f0` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [replay.py](../evidence/xampler/replay.py) | `0b8142acaf2e430beff1074e75cdb99aca9f66de3e83e1ac1369b5145d368a1e` |
| [results.json](../evidence/xampler/results.json) | `2bba22b84d38789e01d7ee1e3e58bf05d607473c98b6559866f7130761ab1d90` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1731436840](https://github.com/adewale/xampler/actions/runs/45729702985) | dynamic | success |
| [github_actions in /. - Update #1731436761](https://github.com/adewale/xampler/actions/runs/45729702073) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1715445703](https://github.com/adewale/xampler/actions/runs/44430120563) | dynamic | success |
| [github_actions in /. - Update #1715445644](https://github.com/adewale/xampler/actions/runs/44430115442) | dynamic | success |
| [github_actions in / for actions/checkout, astral-sh/setup-uv, actions/setup-node - Update #1697098908](https://github.com/adewale/xampler/actions/runs/43128285591) | dynamic | success |
| [github_actions in /. - Update #1697098816](https://github.com/adewale/xampler/actions/runs/43128283139) | dynamic | success |
| [github_actions in /. - Update #1683227038](https://github.com/adewale/xampler/actions/runs/42038195589) | dynamic | success |
| [github_actions in /. - Update #1683226884](https://github.com/adewale/xampler/actions/runs/42038187608) | dynamic | success |
| [CI](https://github.com/adewale/xampler/actions/runs/42038174589) | push | success |
| [Action pinning](https://github.com/adewale/xampler/actions/runs/42038174600) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#5 Bump the github-actions group with 3 updates](https://github.com/adewale/xampler/pull/5) | 1 |
