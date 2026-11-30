# adewale/livecore

The fork writes ELF note header lengths that include alignment padding. A real output file advertised 8 name bytes and 44 descriptor bytes for a 5-byte owner and 43-byte file-mapping record. The native gate ran zero behavioral tests. Upstream history records the matching repair and tests.

Frozen default branch `main` at [`7f179ff01f30`](https://github.com/adewale/livecore/tree/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c).

## Reviewed scope

28 tracked files, two workflows and one *_test.go file containing a workload main. Reviewed the inherited ELF note writer, its production caller, the hosted Go selection and the manual file/consumer checks. Exercised the full default Go test command and a focused two-note writer fixture. Capture, pause timing and memory copying were outside the behavioral sample. The November 26 comparison records three fork-only workflow commits. README.md:37 installs the upstream module.

**Hosted Go build and default test discovery** — .github/workflows/go.yml:24 builds all packages and runs go test -v ./... on main pushes and PRs targeting main.

Exact-SHA November 5 main push and latest observed branch Go run 42037579124, job 127279620531, succeeded. The archived job log reports Go 1.25.14, seven packages without tests and the benchmark package with no tests to run. The local Go 1.27.4 replay selected the same eight packages.

**Manual artifact inspection and downstream profiling** — test/validate.sh:39 invokes file/readelf. scripts/ci.sh:146 checks a live profile and scripts/ci.sh:166 checks the captured artifact with grf. Neither hosted workflow selects either script.

Ran only readelf -n on the pinned writer artifact. It displayed NT_FILE and /a at a reported size of 0x2c and exited 0. Full manual capture and downstream grf runs were unexecuted. No grf executable was available.

**Workflow action references** — .github/workflows/action-pinning.yml:29 checks immutable workflow references on push, pull request, merge group and manual dispatch.

Exact-SHA and latest observed main Action pinning run 42037579156, job 127279620547, succeeded. The check has a separate workflow-policy contract.

## Findings and retained proof

### ELF note headers count alignment bytes as data

ELF note headers advertise the lengths of the terminated owner name and the descriptor. Padding aligns the following field or record.

internal/elfcore/notes.go:29 rounds both lengths and internal/elfcore/notes.go:34 writes the rounded values to the header. The real writer at internal/elfcore/writer.go:59 emitted the fixture through the same path called at livecore.go:365. The NT_FILE header read (8,44), expected (5,43). The following AUXV header read (8,16), expected (5,16). Both records were physically aligned, and the second began at byte 64. Correcting the two declared lengths alone made the same reader pass.

Expected behavior comes from DESIGN.md:10 promises a standards-compliant core. The System V ABI Program Header chapter, Note Section, defines namesz and descsz separately from padding. Go 1.27.4's independent ELF linker also writes the declared lengths before padding each field (src/cmd/link/internal/ld/elf.go:1439). A single NT_FILE mapping here has two 8-byte header words, three 8-byte mapping words and the three bytes of the NUL-terminated path /a, for 43 bytes total.

Carry the upstream note-size correction and its regression when synchronizing this fork. Keep both field lengths and adjacent record placement in the assertion.

History comparison — known replay — upstream commit 859774fae408f017e2a4243eb37a073824983431, listed in the November 26 newer-upstream-commits evidence, names this exact repair and tests. November 26 livecore-01 exercised offsets inside NT_FILE. The November 29 failed-replacement report concerned publication at an existing path. November 23 found only workflow pinning in fork PR #1.

Evidence classification — witnessed, product behavior.

[internal/elfcore/writer.go L59](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/writer.go#L59) [internal/elfcore/notes.go L29](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/notes.go#L29) [internal/elfcore/notes.go L34](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/notes.go#L34) [livecore.go L365](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/livecore.go#L365) [DESIGN.md L10](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/DESIGN.md#L10)

### The hosted Go command selects no behavioral tests for the note writer

The caller requires an NT_FILE record for the file table and an NT_AUXV record for the auxiliary vector. An ELF reader must be able to identify each by its tag.

.github/workflows/go.yml:28 invokes normal Go discovery. benchmark/pause_test.go:15 declares main. The full unchanged gate exited 0 for the pinned source and again after the encoder tagged every note as AUXV. On the corrected length baseline the independent reader rejected that same tag change with 'first note type 0x6, want NT_FILE'. test/validate.sh:48 displays notes. Its readelf -n command accepted the writer's incorrect lengths.

Expected behavior comes from internal/elfcore/notes.go:124 and internal/elfcore/notes.go:131 construct the two distinct notes. internal/elfcore/types.go:63 names their Linux note types. The fixture reader uses the format's literal tag values and the expected contents of each input record.

Place the regression in internal/elfcore so the current workflow selects it. Keep the manual artifact display as a diagnostic.

History comparison — known replay — November 26 livecore-01 established zero Go tests with an NT_FILE page-unit error. November 26 livecore-02 showed the manual validator accepting an ordinary executable. This control used a wrong note tag and a standards-invalid header in a genuine ET_CORE file.

Evidence classification — witnessed, gate selection, missed fault.

[internal/elfcore/notes.go L124](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/notes.go#L124) [internal/elfcore/notes.go L131](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/notes.go#L131) [internal/elfcore/types.go L63](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/types.go#L63) [.github/workflows/go.yml L28](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/.github/workflows/go.yml#L28) [benchmark/pause_test.go L15](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/benchmark/pause_test.go#L15) [test/validate.sh L48](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/test/validate.sh#L48)

### Keep the downstream profile comparison

The supported goref consumer should recover the fixture workload from a real capture and from a separately acquired live profile.

scripts/ci.sh:146 obtains the live baseline, scripts/ci.sh:166 processes the core, and scripts/ci.sh:174 and scripts/ci.sh:185 check for wasteMemory in each profile. These two consumer paths test integration that a synthetic note record cannot establish. Source inspection only.

Expected behavior comes from README.md:9 names the consumer. test/httpserver/main.go:30 starts wasteMemory and test/httpserver/main.go:163 defines the identifiable workload.

Retain this manual consumer check alongside any package-level ELF regression.

History comparison — no finding — November 26 retained_good_tests, scripts/ci.sh:164, identified the same independent downstream contract. The November 29 writer publication check addresses another boundary.

Evidence classification — retained.

[test/httpserver/main.go L30](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/test/httpserver/main.go#L30) [test/httpserver/main.go L163](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/test/httpserver/main.go#L163) [scripts/ci.sh L146](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/scripts/ci.sh#L146) [scripts/ci.sh L166](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/scripts/ci.sh#L166) [scripts/ci.sh L174](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/scripts/ci.sh#L174) [scripts/ci.sh L185](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/scripts/ci.sh#L185) [README.md L9](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/README.md#L9)

## Executed checks

**Baseline** — Exit 0. Seven packages reported no test files. The benchmark package reported no tests to run. Go 1.27.4 linux/amd64, cached dependency v0.37.0, offline.

```text
From packet root: python3 evidence/public/livecore/replay.py, phase 'unchanged repository gate' (go test -count=1 -v ./... in a private pinned copy).
```

**Fault** — Exit 0 with the same eight-package selection and zero behavioral tests.

```text
replay.py, phase 'note type fault through unchanged gate': make the note encoder write NT_AUXV for each record, then run go test -count=1 -v ./... in the scratch copy.
```

**Baseline** — Exit 1. The physical record boundaries passed. The two logical-length assertions read (8,44) and (8,16) against (5,43) and (5,16).

```text
replay.py, phase 'independent file reader against pinned writer': go test -count=1 -v -run '^TestAuditNoteRecords$' ./internal/elfcore with note_probe_test.go.
```

**Control** — Exit 0. The tool displayed NT_FILE, /a, data size 0x2c, then NT_AUXV. This ran one command from the script.

```text
replay.py, phase 'manual readelf display on pinned writer artifact': readelf -n on the same emitted file.
```

**Control** — Exit 0. Both length pairs and physical record placement passed.

```text
replay.py, phase 'correct only declared lengths': rerun TestAuditNoteRecords after setting n_namesz to len(name)+1 and n_descsz to len(data) in scratch.
```

**Fault** — Exit 1 at the first note's tag. The independent lengths subtest still passed.

```text
replay.py, phase 'same type fault through independent reader': rerun TestAuditNoteRecords with the AUXV-only tag on the length-corrected baseline.
```

**Allowed** — Exit 0. Both asserted field lengths and the following record's location were preserved.

```text
replay.py, phase 'equivalent physical padding calculation': rerun TestAuditNoteRecords with four-byte storage alignment computed by integer division and multiplication.
```

## Invariant owner and independent checks

NoteWriter.WriteNote owns the wire header and padded payload. Derive declared lengths from Name and Data and reserve rounded lengths for physical placement. ELFWriter.calculateNoteSize at internal/elfcore/notes.go:69 independently plans the stored span. A shared layout calculation can keep planned and emitted spans consistent. Keep the independent wire reader and the downstream consumer test as separate checks.

## Proposed pull requests

### Defer · Sync upstream’s ELF note-length correction and regression

README.md:37 directs installations upstream. The recorded fork-only changes affect workflows, and upstream 859774fa already names the repair. At the next source sync, verify the ordinary Go gate exercises unequal logical and padded lengths, preserves the adjacent note and rejects a wrong type. A separate fork implementation would repeat upstream work.

No open fork PRs at the frozen revision. Merged #1 touched only .github/dependabot.yml and the two workflow files.

## Limits

- The two-note file used constructed metadata and zero load segments. Live ptrace capture, allocation contents, the grf consumer and performance were unrun. The effect on a particular consumer is unmeasured.
- The correction and type fault were applied only in private copies. The archived upstream commit title identifies the matching repair. Its patch and transplant compatibility were not replayed.

## Tooling observation

The record-placement control passed while the same artifact's logical-length check failed. Distinguishing a reader's exit status from the lengths it displays pinpoints a defect a parser-success check accepts.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/action-pinning.yml](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [.github/workflows/go.yml](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/.github/workflows/go.yml) | `d76499a7dabd6c04edc18e45ff846db816f372ea` |
| [DESIGN.md](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/DESIGN.md) | `c0c42032509567933b58b985a06bf9bce4b6246e` |
| [README.md](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/README.md) | `1955c139bec9a908d013d26fafcdad9de9337339` |
| [benchmark/pause_test.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/benchmark/pause_test.go) | `0681f0bf2eb91ce3e1a97441382afd2c46811775` |
| [go.mod](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/go.mod) | `accdd90e8c8298980bcd3980994787fe72946d57` |
| [go.sum](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/go.sum) | `ff185ac05e84977d641aa66adea430afd5181836` |
| [internal/buffer/manager.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/buffer/manager.go) | `0535518a05413557dee0072adde20e2b6f4a83d8` |
| [internal/elfcore/notes.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/notes.go) | `2bac25e563e1acdd693b5f053e70ee833eca4cea` |
| [internal/elfcore/types.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/types.go) | `66418d0f77b306bb0d7cf81420d0dc46dfbe9f24` |
| [internal/elfcore/writer.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/writer.go) | `2c227081a8b193353dea2891d3f3a43b515cb351` |
| [internal/proc/maps.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/proc/maps.go) | `61d9d1205922a6847e1c0c69076129789e6573cf` |
| [livecore.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/livecore.go) | `3f6b0df61ed004bc1836b5b7838a9431608d0f67` |
| [scripts/ci-container.sh](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/scripts/ci-container.sh) | `4dfb4108623874595fba16d35728fe2aa6e29865` |
| [scripts/ci.sh](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/scripts/ci.sh) | `a59d3e8c0da6de8f321035ffe563207abda77463` |
| [test/httpserver/main.go](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/test/httpserver/main.go) | `ee5621eb30181a69ac47f7baac50a4f4f6816b1a` |
| [test/validate.sh](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/test/validate.sh) | `051d7a3f1c9bb467146d44145dc0777e571c0651` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [note_probe_test.go](../evidence/livecore/note_probe_test.go) | `9846b783c306d8014339a6d7c1b5e3adbeaabf0a571167e27d8bc0908e9acbf4` |
| [receipt.txt](../evidence/livecore/receipt.txt) | `bb53866eda2478c3cdee3128a7b527613add5f64fbbd3c90d19eebee82a28b9c` |
| [replay.py](../evidence/livecore/replay.py) | `783272cdd12c53870db067aabdef57f574cd12ca8f5c2871c24c7623f3727293` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Go](https://github.com/adewale/livecore/actions/runs/42037579124) | push | success |
| [Action pinning](https://github.com/adewale/livecore/actions/runs/42037579156) | push | success |
