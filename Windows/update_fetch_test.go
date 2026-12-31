package main

import (
	"archive/zip"
	"bytes"
	"context"
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"debug/pe"
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
	"unicode/utf16"
)

func TestUpdateVersionOrder(t *testing.T) {
	for _, pair := range [][2]string{{"1.0.0", "0.99.99"}, {"2.10.0", "2.9.12"}, {"2.3.25", "2.3.4"}} {
		a, e := compareVersions(pair[0], pair[1])
		b, be := compareVersions(pair[1], pair[0])
		if a != 1 || b != -1 || e != nil || be != nil {
			t.Fatal(pair)
		}
	}
	for _, bad := range []string{"2.3", "2.3.0-beta", "2.3.-1", "x.y.z", "01.2.3", "1.2.3\n", "1.2.65536"} {
		if _, err := compareVersions(bad, appVersion); err == nil {
			t.Fatal("bad version accepted", bad)
		}
	}
}
func TestUpdateSignatures(t *testing.T) {
	public, private, e := ed25519.GenerateKey(rand.Reader)
	if e != nil {
		t.Fatal(e)
	}
	sign := func(s string) []byte {
		raw := []byte(s)
		body, e := json.Marshal(map[string]string{"payload": base64.StdEncoding.EncodeToString(raw), "signature": base64.StdEncoding.EncodeToString(ed25519.Sign(private, raw))})
		if e != nil {
			t.Fatal(e)
		}
		return body
	}
	digest := strings.Repeat("a", 64)
	target := "windows-x64"
	payload := fmt.Sprintf(`{"version":"%s","notes":"更新说明\n第二行","assets":{"windows-x64":{"file":"SpringLeaf-Windows-x64.zip","sha256":"%s","size":400}}}`, appVersion, digest)
	ok := sign(payload)
	release, err := parseSignedRelease(ok, target, public)
	if err != nil || release.Version != appVersion || release.Size != 400 || release.Notes != "更新说明\n第二行" || release.SHA256 != digest {
		t.Fatal(release, err)
	}
	if err := validateUpdate(target, release); err == nil {
		t.Fatal("same version may be checked but never installed")
	}
	for _, bad := range []string{
		strings.Replace(payload, appVersion, "0.1.0", 1),
		strings.Replace(payload, appVersion, "1.x.3", 1),
		strings.Replace(payload, "SpringLeaf-Windows-x64.zip", "../other.zip", 1),
		strings.Replace(payload, "400", "0", 1),
		strings.Replace(payload, "400", "134217729", 1),
		strings.Replace(payload, "400", "400.0", 1),
		strings.Replace(payload, digest, strings.ToUpper(digest), 1),
		strings.Replace(payload, `"notes":`, `"notes":"bad","notes":`, 1),
		payload + "{}",
	} {
		if _, err := parseSignedRelease(sign(bad), target, public); err == nil {
			t.Fatal("accepted malformed signed data", bad)
		}
	}
	changed := bytes.Clone(ok)
	changed[15] ^= 1
	for _, bad := range [][]byte{changed, []byte(`{"signature":"bad","payload":"AAAA"}`), append(ok, bytes.Repeat([]byte(" "), maxManifestBytes)...)} {
		if _, err := parseSignedRelease(bad, target, public); err == nil {
			t.Fatal("bad envelope")
		}
	}
	if _, err := parseSignedRelease(ok, "win7-x64", public); err == nil {
		t.Fatal("platform missing")
	}
	if _, err := parseSignedRelease(ok, target, make([]byte, 32)); err == nil {
		t.Fatal("wrong signing key")
	}
}

type updateTransport func(*http.Request) (*http.Response, error)

func (f updateTransport) RoundTrip(r *http.Request) (*http.Response, error) { return f(r) }
func testWindowsArchive(t *testing.T, platform string) []byte {
	t.Helper()
	var buf bytes.Buffer
	z := zip.NewWriter(&buf)
	for name, b := range map[string][]byte{"朝夕画历.exe": fixtureUpdatePE(t, platform), "使用说明.txt": []byte("test")} {
		w, e := z.Create(name)
		if e != nil {
			t.Fatal(e)
		}
		if _, e = w.Write(b); e != nil {
			t.Fatal(e)
		}
	}
	if e := z.Close(); e != nil {
		t.Fatal(e)
	}
	return buf.Bytes()
}

func TestUpdateTransport(t *testing.T) {
	data := testWindowsArchive(t, "windows-x64")
	rel := releaseFixture(data, "windows-x64")
	client := releaseClient(time.Second)
	count := 0
	client.Transport = updateTransport(func(req *http.Request) (*http.Response, error) {
		count++
		if req.Method != "GET" || req.URL.String() != releaseRoot+"download/v42.1.0/"+rel.File || req.Header.Get("Authorization") != "" || req.Header.Get("Cookie") != "" {
			t.Fatalf("bad update request %v", req)
		}
		return &http.Response{StatusCode: 200, Body: io.NopCloser(bytes.NewReader(data)), ContentLength: -1}, nil
	})
	var out bytes.Buffer
	if err := downloadWithClient(context.Background(), client, "windows-x64", rel, &out, ""); err != nil || !bytes.Equal(out.Bytes(), data) {
		t.Fatal("download failed", err)
	}
	out.Reset()
	if err := downloadWithClient(context.Background(), client, "win7-x64", rel, &out, ""); err == nil || count != 1 {
		t.Fatal("wrong platform downloaded")
	}
	data[0] ^= 1
	if err := downloadWithClient(context.Background(), client, "windows-x64", rel, &out, ""); err == nil || out.Len() != 0 {
		t.Fatal("bad digest persisted")
	}
	data = append(data, 0)
	if err := downloadWithClient(context.Background(), client, "windows-x64", rel, &out, ""); err == nil || out.Len() != 0 {
		t.Fatal("oversize persisted")
	}
	for location, allowed := range map[string]bool{
		"https://release-assets.githubusercontent.com/object?a=1": true, "https://objects.githubusercontent.com/path": true,
		"https://github-releases.githubusercontent.com/": true, "https://github.com/path": true,
		"https://github.com.invalid/": false, "https://name@github.com/path": false, "http://github.com/": false,
		"https://github.com:444/": false,
	} {
		req, e := http.NewRequest("GET", location, nil)
		if e != nil {
			t.Fatal(e)
		}
		if (client.CheckRedirect(req, nil) == nil) != allowed {
			t.Fatal(location)
		}
	}
}

func releaseFixture(data []byte, platform string) updateRelease {
	return updateRelease{Version: "42.1.0", File: releaseFiles[platform], Size: int64(len(data)), SHA256: fmt.Sprintf("%x", sha256.Sum256(data))}
}

// Synthetic, non-runnable PE headers keep tests independent of a real release.
func fixtureUpdatePE(t *testing.T, platform string) []byte {
	t.Helper()
	machine := map[string]uint16{"windows-x64": pe.IMAGE_FILE_MACHINE_AMD64, "win7-x64": pe.IMAGE_FILE_MACHINE_AMD64, "windows-x86": pe.IMAGE_FILE_MACHINE_I386, "win7-x86": pe.IMAGE_FILE_MACHINE_I386, "windows-arm64": pe.IMAGE_FILE_MACHINE_ARM64}[platform]
	var out bytes.Buffer
	put := func(v any) {
		if err := binary.Write(&out, binary.LittleEndian, v); err != nil {
			t.Fatal(err)
		}
	}
	dos := make([]byte, 128)
	copy(dos, "MZ")
	dos[60] = 128
	out.Write(dos)
	out.WriteString("PE\x00\x00")
	var opt any = pe.OptionalHeader64{Magic: 0x20b, Subsystem: pe.IMAGE_SUBSYSTEM_WINDOWS_GUI, NumberOfRvaAndSizes: 16}
	if machine == pe.IMAGE_FILE_MACHINE_I386 {
		opt = pe.OptionalHeader32{Magic: 0x10b, Subsystem: pe.IMAGE_SUBSYSTEM_WINDOWS_GUI, NumberOfRvaAndSizes: 16}
	}
	put(pe.FileHeader{Machine: machine, NumberOfSections: 1, SizeOfOptionalHeader: uint16(binary.Size(opt)), Characteristics: pe.IMAGE_FILE_EXECUTABLE_IMAGE})
	put(opt)
	put(pe.SectionHeader32{Name: [8]byte{'.', 'r', 's', 'r', 'c'}, PointerToRawData: 512, SizeOfRawData: 512})
	out.Write(make([]byte, 512-out.Len()))
	put(utf16.Encode([]rune("\x00SpringLeaf\x0042.1.0\x00")))
	if strings.HasPrefix(platform, "win7-") {
		out.WriteString("{35138b9a-5d96-4fbd-8e2d-a2440225f93a}")
	} else {
		out.WriteString("{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}")
	}
	out.Write(make([]byte, 1024-out.Len()))
	return out.Bytes()
}

func TestUpdateArchive(t *testing.T) {
	path := filepath.Join(t.TempDir(), "release.zip")
	archive := func(exe, note string, program []byte) []byte {
		t.Helper()
		var buf bytes.Buffer
		z := zip.NewWriter(&buf)
		for i, name := range []string{exe, note} {
			w, e := z.Create(name)
			if e != nil {
				t.Fatal(e)
			}
			if i == 0 {
				_, e = w.Write(program)
			} else {
				_, e = io.WriteString(w, "说明")
			}
			if e != nil {
				t.Fatal(e)
			}
		}
		if e := z.Close(); e != nil {
			t.Fatal(e)
		}
		if e := os.WriteFile(path, buf.Bytes(), 0600); e != nil {
			t.Fatal(e)
		}
		return buf.Bytes()
	}
	for platform := range releaseFiles {
		name, note := "朝夕画历.exe", "使用说明.txt"
		if strings.HasPrefix(platform, "win7-") {
			name, note = "SpringLeaf.exe", "README.txt"
		}
		program := fixtureUpdatePE(t, platform)
		data := archive(name, note, program)
		rel := releaseFixture(data, platform)
		actual, e := verifiedExecutable(path, platform, rel)
		if e != nil || !bytes.Equal(actual, program) {
			t.Fatal(platform, e)
		}
		rel.Version = "42.2.0"
		if _, e := verifiedExecutable(path, platform, rel); e == nil {
			t.Fatal("wrong app version")
		}
		for other := range releaseFiles {
			if other != platform && checkReleasePE(program, other, "42.1.0") == nil {
				t.Fatal("wrong architecture or system", other, platform)
			}
		}
		for _, bad := range [][2]string{{"../" + name, note}, {name, name}, {name, "extra.dll"}} {
			data = archive(bad[0], bad[1], program)
			if _, e := verifiedExecutable(path, platform, releaseFixture(data, platform)); e == nil {
				t.Fatal("bad structure", bad)
			}
		}
		data = archive(name, note, []byte("invalid PE"))
		if _, e := verifiedExecutable(path, platform, releaseFixture(data, platform)); e == nil {
			t.Fatal("non-PE")
		}
	}
}

func TestUpdateMirrorFallback(t *testing.T) {
	const origin = "https://test.example.org"
	const platform = "windows-x64"
	data := testWindowsArchive(t, platform)
	rel := releaseFixture(data, platform)
	pub, priv, e := ed25519.GenerateKey(rand.Reader)
	if e != nil {
		t.Fatal(e)
	}
	payload := []byte(fmt.Sprintf(`{"version":%q,"notes":"hello","assets":{"windows-x64":{"file":%q,"sha256":%q,"size":%d}}}`, rel.Version, rel.File, rel.SHA256, rel.Size))
	manifest, e := json.Marshal(map[string]string{"payload": base64.StdEncoding.EncodeToString(payload), "signature": base64.StdEncoding.EncodeToString(ed25519.Sign(priv, payload))})
	if e != nil {
		t.Fatal(e)
	}
	for _, action := range []string{"ok", "redirect", "invalid", "badSignature", "timeout", "insecure", "missing"} {
		t.Run(action, func(t *testing.T) {
			mirror := origin
			if action == "insecure" {
				mirror = "http://test.example.org"
			}
			if action == "missing" {
				mirror = ""
			}
			client := releaseClient(time.Second)
			var github, custom int
			client.Transport = updateTransport(func(r *http.Request) (*http.Response, error) {
				if r.URL.Scheme != "https" || r.URL.User != nil || r.Header.Get("Cookie") != "" || r.Header.Get("Authorization") != "" {
					t.Fatal("invalid request")
				}
				var b []byte
				switch r.URL.String() {
				case origin + "/update.json":
					b = manifest
					custom++
				case origin + "/releases/v42.1.0/" + rel.File:
					b = data
					custom++
				case releaseManifest:
					b = manifest
					github++
				case releaseRoot + "download/v42.1.0/" + rel.File:
					b = data
					github++
				default:
					t.Fatal("unexpected location", r.URL)
				}
				if r.URL.Host == "test.example.org" {
					switch action {
					case "redirect":
						return &http.Response{StatusCode: 302, Body: http.NoBody, Header: http.Header{"Location": []string{"https://github.com/bad"}}}, nil
					case "invalid":
						b = []byte("not the expected package")
					case "badSignature":
						b = bytes.Clone(b)
						b[len(b)/3] ^= 1
					case "timeout":
						deadline, _ := r.Context().Deadline()
						if time.Until(deadline) > time.Second {
							t.Fatal("mirror not bounded")
						}
						return nil, context.DeadlineExceeded
					}
				}
				return &http.Response{StatusCode: 200, ContentLength: int64(len(b)), Body: io.NopCloser(bytes.NewReader(b))}, nil
			})
			ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
			defer cancel()
			release, e := checkWithClient(ctx, client, platform, pub, mirror)
			if e != nil || release.File != rel.File || release.Version != rel.Version || release.SHA256 != rel.SHA256 {
				t.Fatal(e, release)
			}
			var out bytes.Buffer
			if e = downloadWithClient(ctx, client, platform, release, &out, mirror); e != nil || !bytes.Equal(out.Bytes(), data) {
				t.Fatal("download", e)
			}
			wantCustom, wantGitHub := 2, 2
			if action == "ok" {
				wantGitHub = 0
			}
			if action == "insecure" || action == "missing" {
				wantCustom = 0
			}
			if github != wantGitHub || custom != wantCustom {
				t.Fatalf("unexpected requests mirror=%d github=%d", custom, github)
			}
		})
	}
}
