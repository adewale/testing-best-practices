package elfcore_test

import (
	"bytes"
	"debug/elf"
	"encoding/binary"
	"errors"
	"os"
	"os/signal"
	"path/filepath"
	"syscall"
	"testing"

	"github.com/bradfitz/livecore/internal/elfcore"
)

// This input exercises the writer with one synthetic auxiliary-vector note and
// no process memory. Its note contains AT_PAGESZ and the terminating AT_NULL.
func sampleInfo(pageSize uint64) *elfcore.CoreInfo {
	data := make([]byte, 32)
	binary.LittleEndian.PutUint64(data[0:8], 6)
	binary.LittleEndian.PutUint64(data[8:16], pageSize)
	return &elfcore.CoreInfo{Notes: []elfcore.Note{{
		Name: "CORE", Type: elfcore.NT_AUXV, Data: data,
	}}}
}

func writeInitialCore(t *testing.T, path string) []byte {
	t.Helper()
	writer, err := elfcore.NewELFWriter(path, sampleInfo(4096), nil)
	if err != nil {
		t.Fatal(err)
	}
	if err := writer.WriteCore(); err != nil {
		t.Fatal(err)
	}
	if err := writer.Close(); err != nil {
		t.Fatal(err)
	}
	file, err := elf.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	if file.Type != elf.ET_CORE || len(file.Progs) != 1 || file.Progs[0].Type != elf.PT_NOTE {
		t.Fatal("expected a core file with one note segment")
	}
	raw, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	t.Logf("completed file = %d bytes, ELF type %v, program header %v", len(raw), file.Type, file.Progs[0].Type)
	return raw
}

func TestInitialCoreIsReadable(t *testing.T) {
	writeInitialCore(t, filepath.Join(t.TempDir(), "output.core"))
}

func TestPreserveCompletedCoreOnWriteFailure(t *testing.T) {
	path := filepath.Join(t.TempDir(), "output.core")
	original := writeInitialCore(t, path)

	writer, err := elfcore.NewELFWriter(path, sampleInfo(8192), nil)
	if err != nil {
		t.Fatal(err)
	}
	afterOpen, err := os.Stat(path)
	if err != nil {
		t.Fatal(err)
	}
	t.Logf("published path immediately after opening replacement = %d bytes", afterOpen.Size())

	var originalLimit syscall.Rlimit
	if err := syscall.Getrlimit(syscall.RLIMIT_FSIZE, &originalLimit); err != nil {
		t.Fatal(err)
	}
	limit := originalLimit
	limit.Cur = 64
	signal.Ignore(syscall.SIGXFSZ)
	defer signal.Reset(syscall.SIGXFSZ)
	if err := syscall.Setrlimit(syscall.RLIMIT_FSIZE, &limit); err != nil {
		t.Fatal(err)
	}
	writeErr := writer.WriteCore()
	if err := syscall.Setrlimit(syscall.RLIMIT_FSIZE, &originalLimit); err != nil {
		t.Fatal(err)
	}
	if err := writer.Close(); err != nil {
		t.Fatal(err)
	}
	if !errors.Is(writeErr, syscall.EFBIG) {
		t.Fatalf("expected the kernel to reject the write, got %v", writeErr)
	}
	remaining, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	file, parseErr := elf.Open(path)
	if parseErr == nil {
		file.Close()
	}
	t.Logf("write error = %v; published file = %d bytes; ELF reader = %v", writeErr, len(remaining), parseErr)
	if !bytes.Equal(remaining, original) {
		t.Fatalf("previous completed core was replaced during a failed write: wanted %d original bytes, got %d", len(original), len(remaining))
	}
}
