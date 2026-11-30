# livecore loses the previous core when a replacement write fails

Revision `7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c` on `main`. Scope covers the output path supplied on the command line, the ELF writer that opens it, and what another reader can open by that name.

**Candidate reliability defect with observed data loss.** Reusing an output name made a previously readable core disappear as soon as the new writer opened the path. When the new write failed, only the ELF file header remained and its advertised program header was missing. The command reports the write error. A reader opening the path afterward has lost the previous capture. The documented CLI accepts an output name and leaves the overwrite policy unspecified. The run demonstrates truncation on a failed replacement. Treating retention of the previous core as a required contract remains a design decision. [README.md:21–25](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/README.md#L21-L25) · [livecore.go:48–60](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/livecore.go#L48-L60) · [livecore.go:357–373](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/livecore.go#L357-L373)

| State of the requested path | Transition and owner |
| --- | --- |
| Previous core is complete | The CLI passes the same output name to `NewELFWriter`. Its `os.Create` truncates that name immediately. [internal/elfcore/writer.go:21–35](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/writer.go#L21-L35) |
| Replacement is partially written | `WriteCore` writes the ELF header, program headers, notes, and load segments in order. A reader looking up the name sees the portion already written. [internal/elfcore/writer.go:42–68](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/writer.go#L42-L68) |
| Write succeeds or fails | Success leaves the new file. On failure the CLI returns an error and the deferred close leaves the partial file at the same name. [livecore.go:359–373](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/livecore.go#L359-L373) · [internal/elfcore/writer.go:37–40](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/internal/elfcore/writer.go#L37-L40) |

One operation could own replacement of a regular output file. It would write a temporary file in the destination directory, check the write and close results, and rename it over the destination only after both succeed. With that order, a reader opening the name during a new capture can still read the previous complete file. The write and close checks remain necessary because the filesystem can fail independently.

**Local check.** A Go test overlay ran the pinned `NewELFWriter`, `WriteCore`, and `Close` on real regular files. The control produced a 172-byte file that Go's `debug/elf` opened as `ET_CORE` with one `PT_NOTE`. The replacement test observed 0 bytes just after opening the writer. It then set a 64-byte file size limit in the test process, which caused the kernel to reject the program-header write with `EFBIG`. The reader found 64 bytes and returned `EOF`. The control passed and the preservation assertion failed. [Test](../../evidence/public/livecore/publication_test.go) · [Recorded output](../../evidence/public/livecore/result.txt)

The fixture supplies one synthetic auxiliary-vector note and no memory segments. It exercises the output writer in isolation. The limit is applied after opening the replacement to induce a late storage failure. The capture phases, full CLI, and repository integration script were outside this run. The script reads headers from successful outputs. [test/validate.sh:21–50](https://github.com/adewale/livecore/blob/7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c/test/validate.sh#L21-L50)

Run from the audit directory with the cached Go 1.27.4 toolchain and module dependency. The focused command exited 1. [Runner](../../evidence/public/livecore/run.sh)

```sh
GO=/tmp/test-audit-toolchain/go/bin/go GOCACHE=/tmp/state-skill-go-cache GOPATH=/tmp/test-audit-gopath bash evidence/public/livecore/run.sh sources/livecore
```

<!-- audit-record
{"revision":"7f179ff01f30bdd3d371ca9d9ca9b4822ede2d0c","read":["README.md","go.mod","livecore.go","internal/elfcore/writer.go","internal/elfcore/notes.go","internal/elfcore/types.go","internal/buffer/manager.go","test/validate.sh"],"executions":["Go test overlay on ./internal/elfcore at the pinned revision, normal output passed and replacement-preservation failed with EFBIG, a 64-byte file and an EOF from debug/elf; exit 1."],"findings":[{"class":"candidate","title":"A failed replacement leaves a partial core at the path of the previous complete core"}]}
-->
