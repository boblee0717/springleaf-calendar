// Validate each GUI executable, assemble a UTF-8 Windows ZIP, and verify every
// extracted byte against the expected payload. No external ZIP tool required.
package main

import (
	"archive/zip"
	"bytes"
	"debug/buildinfo"
	"debug/pe"
	"encoding/binary"
	"flag"
	"fmt"
	"io"
	"log"
	"os"
	"path/filepath"
	"strings"
	"unicode/utf16"
)

const name = "朝夕画历"
const version = "2.3.0"

var legacy = flag.Bool("win7", false, "validate and package only Windows 7 x86 and x64")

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
	var subsystem, osMajor, osMinor, subMajor, subMinor uint16
	switch h := f.OptionalHeader.(type) {
	case *pe.OptionalHeader32:
		subsystem = h.Subsystem
		osMajor, osMinor = h.MajorOperatingSystemVersion, h.MinorOperatingSystemVersion
		subMajor, subMinor = h.MajorSubsystemVersion, h.MinorSubsystemVersion
	case *pe.OptionalHeader64:
		subsystem = h.Subsystem
		osMajor, osMinor = h.MajorOperatingSystemVersion, h.MinorOperatingSystemVersion
		subMajor, subMinor = h.MajorSubsystemVersion, h.MinorSubsystemVersion
	}
	require(subsystem == pe.IMAGE_SUBSYSTEM_WINDOWS_GUI, "console subsystem")
	sec := f.Section(".rsrc")
	require(sec != nil && sec.Size > 0, "missing PE resources")
	data, e := sec.Data()
	must(e)
	for _, term := range []string{"asInvoker", "PerMonitorV2", "Microsoft.Windows.Common-Controls"} {
		require(bytes.Contains(data, []byte(term)), "missing "+term)
	}
	if *legacy {
		require(bytes.Contains(data, []byte("{35138b9a-5d96-4fbd-8e2d-a2440225f93a}")), "missing Windows 7 manifest")
		require(osMajor == 6 && osMinor == 1 && subMajor == 6 && subMinor == 1, "unexpected Windows 7 PE target")
		info, err := buildinfo.ReadFile(path)
		must(err)
		require(info.GoVersion == "go1.20.14", "use the last official Windows 7 Go release")
		imports, err := f.ImportedSymbols()
		must(err)
		require(len(imports) > 0, "empty static imports")
		for _, symbol := range imports {
			require(!strings.Contains(symbol, "GetDpiForWindow:") && !strings.Contains(symbol, "WaitOnAddress:") && !strings.Contains(strings.ToLower(symbol), "bcryptprimitives.dll"), "newer Windows import: "+symbol)
		}
		fmt.Printf("PASS %s · PE OS %d.%d / GUI %d.%d · %s · %d static imports\n", path, osMajor, osMinor, subMajor, subMinor, info.GoVersion, len(imports))
	}
	for _, term := range []string{version, name} {
		var wide bytes.Buffer
		must(binary.Write(&wide, binary.LittleEndian, utf16.Encode([]rune(term))))
		require(bytes.Contains(data, wide.Bytes()), "missing "+term)
	}
	require(bytes.Count(data, []byte{137, 80, 78, 71, 13, 10, 26, 10}) >= 4, "missing icon variants")
}

func pack(arch string, machine uint16) {
	folder := filepath.Join("dist", arch)
	exe, guide, readme := name+".exe", "使用说明.txt", "README.md"
	out := filepath.Join("dist", "SpringLeaf-Windows-"+arch+".zip")
	if *legacy {
		folder = filepath.Join("dist", "win7-"+arch)
		exe, guide, readme = "SpringLeaf.exe", "README.txt", "WIN7.md"
		out = filepath.Join("dist", "SpringLeaf-Windows7-"+arch+".zip")
	}
	app := filepath.Join(folder, exe)
	code := read(app)
	require(len(code) > 2_000_000, "missing program or data")
	checkImage(app, machine)
	note := strings.ReplaceAll(string(read(readme)), "\n", "\r\n")
	desc := []byte("\ufeff" + name + "  " + version + "  ·  " + arch + "\r\n\r\n" + note)
	must(os.WriteFile(filepath.Join(folder, guide), desc, 0644))
	payload := map[string][]byte{exe: code, guide: desc}
	f, e := os.Create(out)
	must(e)
	z := zip.NewWriter(f)
	for _, filename := range []string{exe, guide} {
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
		if !*legacy {
			require(entry.Flags&0x800 != 0, "non-UTF-8 ZIP name")
		}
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
	flag.Parse()
	pack("x64", pe.IMAGE_FILE_MACHINE_AMD64)
	pack("x86", pe.IMAGE_FILE_MACHINE_I386)
	if !*legacy {
		pack("arm64", pe.IMAGE_FILE_MACHINE_ARM64)
	}
}
