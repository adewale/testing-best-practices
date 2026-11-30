package elfcore

import (
	"bytes"
	"debug/elf"
	"encoding/binary"
	"io"
	"os"
	"path/filepath"
	"testing"
)

// The fixture uses a single file mapping with a zero file offset. The note
// descriptor is two 8-byte counts, three 8-byte mapping fields, and "/a\x00".
func TestAuditNoteRecords(t *testing.T) {
	fileNote := createFileNote([]FileEntry{{Start: 0x400000, End: 0x401000, Path: "/a"}})
	terminator := Note{Name: "CORE", Type: NT_AUXV, Data: make([]byte, 16)}
	info := &CoreInfo{Notes: []Note{fileNote, terminator}}
	path := filepath.Join(t.TempDir(), "notes.core")
	writer, err := NewELFWriter(path, info, nil)
	if err != nil {
		t.Fatal(err)
	}
	if err := writer.WriteCore(); err != nil {
		t.Fatal(err)
	}
	if err := writer.Close(); err != nil {
		t.Fatal(err)
	}
	if target := os.Getenv("AUDIT_CORE_COPY"); target != "" {
		b, err := os.ReadFile(path)
		if err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(target, b, 0600); err != nil {
			t.Fatal(err)
		}
	}
	f, err := elf.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	if f.Type != elf.ET_CORE || len(f.Progs) != 1 || f.Progs[0].Type != elf.PT_NOTE {
		t.Fatalf("expected one PT_NOTE in an ET_CORE file, got %v with %v segments", f.Type, len(f.Progs))
	}
	p, err := io.ReadAll(f.Progs[0].Open())
	if err != nil {
		t.Fatal(err)
	}
	// With 4-byte ELF note alignment, the two physical records occupy 64
	// and 36 bytes, regardless of the lengths the header advertises.
	if len(p) != 100 {
		t.Fatalf("PT_NOTE physical span %d, want 100", len(p))
	}
	t.Run("record_boundaries", func(t *testing.T) {
		if got := binary.LittleEndian.Uint32(p[8:12]); got != 0x46494c45 {
			t.Errorf("first note type %#x, want NT_FILE", got)
		}
		if !bytes.Equal(p[12:20], []byte{'C', 'O', 'R', 'E', 0, 0, 0, 0}) || !bytes.Equal(p[60:64], []byte{'/', 'a', 0, 0}) {
			t.Errorf("unexpected stored name, file path, or padding: %x / %x", p[12:20], p[60:64])
		}
		if got := binary.LittleEndian.Uint32(p[72:76]); got != 6 {
			t.Errorf("second note type %#x at byte 64, want NT_AUXV", got)
		}
		if !bytes.Equal(p[84:100], make([]byte, 16)) {
			t.Errorf("wrong AUXV terminator: %x", p[84:100])
		}
	})
	t.Run("advertised_lengths", func(t *testing.T) {
		for _, row := range []struct {
			offset     int
			name, desc uint32
		}{{0, 5, 43}, {64, 5, 16}} {
			name := binary.LittleEndian.Uint32(p[row.offset:])
			desc := binary.LittleEndian.Uint32(p[row.offset+4:])
			t.Logf("note at %d advertises namesz=%d descsz=%d", row.offset, name, desc)
			if name != row.name || desc != row.desc {
				t.Errorf("lengths at %d = (%d,%d), want (%d,%d)", row.offset, name, desc, row.name, row.desc)
			}
		}
	})
}
