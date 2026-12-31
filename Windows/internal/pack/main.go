// Validate each GUI executable, assemble a UTF-8 Windows ZIP, and verify every
// extracted byte against the expected payload. No external ZIP tool required.
package main

import (
	"archive/zip"
	"bytes"
	"debug/pe"
	"encoding/binary"
	"fmt"
	"io"
	"log"
	"os"
	"path/filepath"
	"strings"
	"unicode/utf16"
)

const name = "朝夕画历"

func must(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
func require(ok bool, reason string) {
	if !ok {
		log.Fatal(reason)
	}
}
func read(path string) []byte {
	data, err := os.ReadFile(path)
	must(err)
	require(len(data) > 0, "empty file: "+path)
	return data
}

func checkImage(path string, machine uint16) {
	f, e := pe.Open(path)
	must(e)
	defer f.Close()
	require(f.Machine == machine, "unexpected machine")
	var subsystem uint16
	switch h := f.OptionalHeader.(type) {
	case *pe.OptionalHeader32:
		subsystem = h.Subsystem
	case *pe.OptionalHeader64:
		subsystem = h.Subsystem
	}
	require(subsystem == pe.IMAGE_SUBSYSTEM_WINDOWS_GUI, "console subsystem")
	sec := f.Section(".rsrc")
	require(sec != nil && sec.Size > 0, "missing PE resources")
	data, e := sec.Data()
	must(e)
	for _, term := range []string{"asInvoker", "PerMonitorV2", "Microsoft.Windows.Common-Controls"} {
		require(bytes.Contains(data, []byte(term)), "missing "+term)
	}
	for _, term := range []string{"2.2.0", name} {
		var wide bytes.Buffer
		must(binary.Write(&wide, binary.LittleEndian, utf16.Encode([]rune(term))))
		require(bytes.Contains(data, wide.Bytes()), "missing "+term)
	}
	require(bytes.Count(data, []byte{137, 80, 78, 71, 13, 10, 26, 10}) >= 4, "missing icon variants")
}

func pack(arch string, machine uint16) {
	folder := filepath.Join("dist", arch)
	app := filepath.Join(folder, name+".exe")
	code := read(app)
	require(len(code) > 2_000_000, "missing program or data")
	checkImage(app, machine)
	note := strings.ReplaceAll(string(read("README.md")), "\n", "\r\n")
	desc := []byte("\ufeff" + name + "  2.2.0  ·  " + arch + "\r\n\r\n" + note)
	must(os.WriteFile(filepath.Join(folder, "使用说明.txt"), desc, 0644))
	payload := map[string][]byte{name + ".exe": code, "使用说明.txt": desc}
	out := filepath.Join("dist", name+"-Windows-"+arch+".zip")
	f, e := os.Create(out)
	must(e)
	z := zip.NewWriter(f)
	for _, filename := range []string{name + ".exe", "使用说明.txt"} {
		header := &zip.FileHeader{Name: filename, Method: zip.Deflate}
		header.SetMode(0644)
		w, e := z.CreateHeader(header)
		must(e)
		_, e = w.Write(payload[filename])
		must(e)
	}
	must(z.Close())
	must(f.Close())
	reader, e := zip.OpenReader(out)
	must(e)
	defer reader.Close()
	require(len(reader.File) == 2 && len(reader.File) == len(payload), "ZIP file count mismatch")
	for _, entry := range reader.File {
		require(entry.Flags&0x800 != 0, "non-UTF-8 ZIP name")
		r, e := entry.Open()
		must(e)
		contents, e := io.ReadAll(r)
		must(e)
		must(r.Close())
		want, ok := payload[entry.Name]
		require(ok && bytes.Equal(contents, want), "ZIP verification failed")
		delete(payload, entry.Name)
	}
	require(len(payload) == 0, "missing ZIP member")
	fmt.Printf("PASS %s · %04x GUI · 4 icons · UTF-8 · single exe + instructions verified (%d bytes per binary)\n", out, machine, len(code))
}
func main() {
	pack("x64", pe.IMAGE_FILE_MACHINE_AMD64)
	pack("x86", pe.IMAGE_FILE_MACHINE_I386)
	pack("arm64", pe.IMAGE_FILE_MACHINE_ARM64)
}
