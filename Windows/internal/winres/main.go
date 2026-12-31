// Regenerate with "go run ./internal/winres -version 2.3.3" from Windows/.
// Source PNGs are checked in under ../Tools/Leaf.iconset.
// Only the Go standard library is needed. See Microsoft's PE Format (.rsrc),
// Application Manifests and VS_VERSIONINFO specifications for the layouts.
package main

import (
	"bytes"
	"debug/pe"
	"encoding/binary"
	"flag"
	"fmt"
	"image/png"
	"log"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"unicode/utf16"
)

const title = "朝夕画历"
const manifest = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
 <assemblyIdentity type="win32" name="SpringLeaf.Calendar" version="%s" processorArchitecture="*"/>
 <description>朝夕画历</description>
 <dependency><dependentAssembly>
  <assemblyIdentity type="win32" name="Microsoft.Windows.Common-Controls" version="6.0.0.0"
   processorArchitecture="*" publicKeyToken="6595b64144ccf1df" language="*"/>
 </dependentAssembly></dependency>
 <trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges>
  <requestedExecutionLevel level="asInvoker" uiAccess="false"/>
 </requestedPrivileges></security></trustInfo>
 <compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"><application>
  <supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/>
 </application></compatibility>
 <application xmlns="urn:schemas-microsoft-com:asm.v3"><windowsSettings>
  <dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true/pm</dpiAware>
  <dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">PerMonitorV2, PerMonitor</dpiAwareness>
 </windowsSettings></application>
</assembly>`

var le = binary.LittleEndian

func check(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
func packed(items ...any) []byte {
	var buf bytes.Buffer
	for _, x := range items {
		check(binary.Write(&buf, le, x))
	}
	return buf.Bytes()
}
func word(s string) []byte { return packed(utf16.Encode([]rune(s + "\x00"))) }
func pad(b []byte) []byte  { return append(b, make([]byte, (-len(b))&3)...) }

// Text lengths are UTF-16 code units, binary lengths are bytes.
func block(key string, text bool, value []byte, children ...[]byte) []byte {
	var kind uint16
	n := len(value)
	if text {
		kind = 1
		n /= 2
	}
	data := pad(packed(uint16(0), uint16(n), kind, word(key)))
	data = append(data, value...)
	for _, child := range children {
		data = append(pad(data), child...)
	}
	le.PutUint16(data, uint16(len(data)))
	return data
}

func versionData(version string) ([]byte, string) {
	parts := strings.Split(version, ".")
	if len(parts) != 3 {
		log.Fatal("version must be major.minor.patch")
	}
	var numbers [3]uint32
	for i, p := range parts {
		n, e := strconv.ParseUint(p, 10, 16)
		check(e)
		numbers[i] = uint32(n)
	}
	hi, lo := numbers[0]<<16|numbers[1], numbers[2]<<16
	fixed := packed([]uint32{0xfeef04bd, 0x00010000, hi, lo, hi, lo, 0x3f, 0, 0x40004, 1, 0, 0, 0})
	field := func(k, v string) []byte { return block(k, true, word(v)) }
	table := block("080404B0", true, nil,
		field("FileDescription", title), field("FileVersion", version),
		field("InternalName", "SpringLeaf"), field("ProductName", title), field("ProductVersion", version))
	return block("VS_VERSION_INFO", false, fixed,
			block("StringFileInfo", true, nil, table),
			block("VarFileInfo", true, nil, block("Translation", false, packed(uint16(0x804), uint16(1200))))),
		version + ".0"
}

type item struct {
	id   uint32
	data []byte
}
type resourceType struct {
	id    uint32
	items []item
}

func load(iconDir, version string, legacy bool) []resourceType {
	sizes := []int{16, 32, 128, 256}
	group := packed([]uint16{0, 1, uint16(len(sizes))})
	var icons []item
	for i, size := range sizes {
		path := filepath.Join(iconDir, fmt.Sprintf("icon_%dx%d.png", size, size))
		data, e := os.ReadFile(path)
		check(e)
		img, e := png.Decode(bytes.NewReader(data))
		check(e)
		if img.Bounds().Dx() != size || img.Bounds().Dy() != size {
			log.Fatalf("wrong icon size in %s", path)
		}
		id := i + 1
		icons = append(icons, item{uint32(id), data})
		// GRPICONDIRENTRY encodes 256 as zero. The final field is the RT_ICON ID.
		group = append(group, packed(byte(size), byte(size), uint16(0), uint16(1), uint16(32), uint32(len(data)), uint16(id))...)
	}
	// STRINGTABLE block 1 contains strings 0..15, including SCR description 1.
	desc := utf16.Encode([]rune(title))
	names := packed(uint16(0), uint16(len(desc)), desc, [14]uint16{})
	info, full := versionData(version)
	xml := fmt.Sprintf(manifest, full)
	if legacy {
		xml = strings.Replace(xml, "{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}", "{35138b9a-5d96-4fbd-8e2d-a2440225f93a}", 1)
		xml = strings.Replace(xml, ">true/pm<", ">true<", 1)
	}
	return []resourceType{
		{3, icons},
		{6, []item{{1, names}}},
		{14, []item{{1, group}}},
		{16, []item{{1, info}}},
		{24, []item{{1, []byte(xml)}}},
	}
}

// A sorted three-level directory: type -> numeric ID -> language -> data.
// Only the OffsetToData values are relocated when the Go linker assigns RVAs.
func section(types []resourceType) ([]byte, []uint32) {
	const subdir = 1 << 31
	var data []byte
	reserve := func(n int) int { p := len(data); data = append(data, make([]byte, n)...); return p }
	directory := func(n int) int {
		pos := reserve(16 + 8*n)
		le.PutUint16(data[pos+14:], uint16(n))
		return pos
	}
	set := func(dir, idx int, id, off uint32) {
		at := dir + 16 + 8*idx
		le.PutUint32(data[at:], id)
		le.PutUint32(data[at+4:], off)
	}
	root := directory(len(types))
	var offsets []uint32
	var payloads [][]byte
	for i, t := range types {
		names := directory(len(t.items))
		set(root, i, t.id, subdir|uint32(names))
		for j, item := range t.items {
			langs := directory(1)
			set(names, j, item.id, subdir|uint32(langs))
			entry := reserve(16)
			var lang uint32
			if t.id == 16 {
				lang = 0x0804
			}
			set(langs, 0, lang, uint32(entry))
			offsets = append(offsets, uint32(entry))
			payloads = append(payloads, item.data)
		}
	}
	for i, payload := range payloads {
		at := offsets[i]
		le.PutUint32(data[at:], uint32(len(data)))
		le.PutUint32(data[at+4:], uint32(len(payload)))
		data = pad(append(data, payload...))
	}
	return data, offsets
}

func object(data []byte, offsets []uint32, machine, addr32nb uint16) []byte {
	const align4 = 0x00300000 // IMAGE_SCN_ALIGN_4BYTES
	var name [8]byte
	copy(name[:], ".rsrc")
	var relocs []pe.Reloc
	for _, at := range offsets {
		relocs = append(relocs, pe.Reloc{VirtualAddress: at, Type: addr32nb})
	}
	section := pe.SectionHeader32{Name: name, SizeOfRawData: uint32(len(data)), PointerToRawData: 60,
		PointerToRelocations: 60 + uint32(len(data)), NumberOfRelocations: uint16(len(relocs)),
		Characteristics: pe.IMAGE_SCN_CNT_INITIALIZED_DATA | pe.IMAGE_SCN_MEM_READ | align4}
	header := pe.FileHeader{Machine: machine, NumberOfSections: 1,
		PointerToSymbolTable: section.PointerToRelocations + uint32(binary.Size(relocs)), NumberOfSymbols: 1}
	symbol := pe.COFFSymbol{Name: name, SectionNumber: 1, StorageClass: 3}
	return packed(header, section, data, relocs, symbol, uint32(4))
}

func main() {
	dir := flag.String("icons", "../Tools/Leaf.iconset", "source PNG icon set")
	version := flag.String("version", "2.3.3", "application version")
	legacy := flag.Bool("win7", false, "use Windows 7 application context")
	out := flag.String("out", ".", "resource output directory")
	flag.Parse()
	check(os.MkdirAll(*out, 0755))
	data, offsets := section(load(*dir, *version, *legacy))
	for _, arch := range []struct {
		name           string
		machine, reloc uint16
	}{
		{"386", pe.IMAGE_FILE_MACHINE_I386, 7},
		{"amd64", pe.IMAGE_FILE_MACHINE_AMD64, 3},
		{"arm64", pe.IMAGE_FILE_MACHINE_ARM64, 2},
	} {
		if *legacy && arch.name == "arm64" {
			continue
		}
		path := filepath.Join(*out, "resources_windows_"+arch.name+".syso")
		b := object(data, offsets, arch.machine, arch.reloc)
		check(os.WriteFile(path, b, 0644))
		fmt.Println(path, len(b), "bytes")
	}
}
