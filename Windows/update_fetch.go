package main

import (
	"archive/zip"
	"bytes"
	"context"
	"crypto/ed25519"
	"crypto/sha256"
	"debug/pe"
	_ "embed"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"regexp"
	"strconv"
	"strings"
	"time"
	"unicode/utf16"
	"unicode/utf8"
)

//go:embed data/UpdateKey.txt
var releasePublicKey string

const (
	releaseRoot      = "https://github.com/boblee0717/springleaf-calendar/releases/"
	releaseManifest  = releaseRoot + "latest/download/update.json"
	maxManifestBytes = 128 << 10
	maxPackageBytes  = 128 << 20
)

type updateRelease struct {
	Version, Notes, File string
	Size                 int64
	SHA256               string
}

var releaseFiles = map[string]string{
	"windows-x64":   "SpringLeaf-Windows-x64.zip",
	"windows-x86":   "SpringLeaf-Windows-x86.zip",
	"windows-arm64": "SpringLeaf-Windows-arm64.zip",
	"win7-x64":      "SpringLeaf-Windows7-x64.zip",
	"win7-x86":      "SpringLeaf-Windows7-x86.zip",
}
var releaseVersionPattern = regexp.MustCompile(`^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$`)
var releaseDigestPattern = regexp.MustCompile(`^[a-f0-9]{64}$`)

func parseReleaseVersion(s string) ([3]int, error) {
	var parts [3]int
	if !releaseVersionPattern.MatchString(s) {
		return parts, errors.New("无效的更新版本号")
	}
	for i, n := range strings.Split(s, ".") {
		// Each numeric part is a WORD in the application's PE version resource.
		v, err := strconv.ParseUint(n, 10, 16)
		if err != nil {
			return parts, errors.New("更新版本号过大")
		}
		parts[i] = int(v)
	}
	return parts, nil
}
func compareVersions(a, b string) (int, error) {
	left, err := parseReleaseVersion(a)
	if err != nil {
		return 0, err
	}
	right, err := parseReleaseVersion(b)
	if err != nil {
		return 0, err
	}
	for i := range left {
		if left[i] < right[i] {
			return -1, nil
		}
		if left[i] > right[i] {
			return 1, nil
		}
	}
	return 0, nil
}

func releaseClient(timeout time.Duration) *http.Client {
	transport := http.DefaultTransport.(*http.Transport).Clone()
	transport.Proxy = nil
	transport.DisableCompression = true
	transport.DisableKeepAlives = true
	transport.MaxResponseHeaderBytes = 64 << 10
	return &http.Client{Transport: transport, Timeout: timeout, CheckRedirect: func(req *http.Request, via []*http.Request) error {
		u := req.URL
		if len(via) <= 5 && u.Scheme == "https" && u.User == nil {
			switch strings.ToLower(u.Host) {
			case "github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com", "github-releases.githubusercontent.com":
				req.Header.Del("Referer")
				return nil
			}
		}
		return errors.New("更新地址重定向无效")
	}}
}

func releaseGET(ctx context.Context, client *http.Client, url string, limit int64) ([]byte, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return nil, err
	}
	resp, err := client.Do(req)
	if err != nil {
		// GitHub CDN redirects may contain short-lived query parameters.
		if ctx.Err() != nil {
			return nil, ctx.Err()
		}
		return nil, errors.New("无法连接 GitHub 更新服务，请稍后再试")
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("更新服务返回 HTTP %d", resp.StatusCode)
	}
	if resp.ContentLength > limit {
		return nil, errors.New("更新文件超过预期大小")
	}
	body, err := io.ReadAll(io.LimitReader(resp.Body, limit+1))
	if err != nil || int64(len(body)) > limit || len(body) == 0 {
		return nil, errors.New("更新文件长度不正确")
	}
	return body, nil
}

// Use exact field names. Reject duplicate keys instead of accepting whichever
// of two version, size or digest values happens to be decoded last.
func releaseObject(raw []byte) (map[string]json.RawMessage, error) {
	bad := errors.New("更新清单格式无效")
	if !utf8.Valid(raw) {
		return nil, bad
	}
	d := json.NewDecoder(bytes.NewReader(raw))
	if opening, e := d.Token(); e != nil || opening != json.Delim('{') {
		return nil, bad
	}
	fields := make(map[string]json.RawMessage)
	for d.More() {
		k, e := d.Token()
		name, ok := k.(string)
		if e != nil || !ok || fields[name] != nil {
			return nil, bad
		}
		var value json.RawMessage
		if d.Decode(&value) != nil || string(value) == "null" {
			return nil, bad
		}
		fields[name] = value
	}
	if closing, e := d.Token(); e != nil || closing != json.Delim('}') {
		return nil, bad
	}
	if _, e := d.Token(); e != io.EOF {
		return nil, bad
	}
	return fields, nil
}
func releaseBase64(s string) ([]byte, error) {
	b, e := base64.StdEncoding.Strict().DecodeString(s)
	if e != nil || base64.StdEncoding.EncodeToString(b) != s {
		return nil, errors.New("无效的 Base64 内容")
	}
	return b, nil
}

func parseSignedRelease(envelope []byte, platform string, key ed25519.PublicKey) (updateRelease, error) {
	var rel updateRelease
	bad := errors.New("更新清单无效或不适用于此设备")
	if len(key) != ed25519.PublicKeySize || len(envelope) > maxManifestBytes || releaseFiles[platform] == "" {
		return rel, bad
	}
	var encoded, proof string
	w, e := releaseObject(envelope)
	if e != nil || len(w) != 2 || json.Unmarshal(w["payload"], &encoded) != nil || json.Unmarshal(w["signature"], &proof) != nil {
		return rel, bad
	}
	payload, e := releaseBase64(encoded)
	if e != nil {
		return rel, bad
	}
	signature, e := releaseBase64(proof)
	if e != nil || !ed25519.Verify(key, payload, signature) {
		return rel, errors.New("更新清单签名校验失败")
	}
	p, e := releaseObject(payload)
	if e != nil || len(p) != 3 || json.Unmarshal(p["version"], &rel.Version) != nil || json.Unmarshal(p["notes"], &rel.Notes) != nil || strings.ContainsRune(rel.Notes, 0) {
		return rel, bad
	}
	cmp, e := compareVersions(rel.Version, appVersion)
	if e != nil {
		return rel, e
	}
	if cmp < 0 {
		return rel, errors.New("拒绝安装旧版本")
	}
	items, e := releaseObject(p["assets"])
	if e != nil {
		return rel, bad
	}
	for id, data := range items {
		want := releaseFiles[id]
		if id == "macos-arm64" {
			want = "SpringLeaf-macOS-arm64.zip"
		}
		item, err := releaseObject(data)
		var file, digest string
		var size int64
		if err != nil || len(item) != 3 || want == "" || json.Unmarshal(item["file"], &file) != nil || json.Unmarshal(item["size"], &size) != nil || json.Unmarshal(item["sha256"], &digest) != nil ||
			file != want || size <= 0 || size > maxPackageBytes || !releaseDigestPattern.MatchString(digest) {
			return updateRelease{}, bad
		}
		if id == platform {
			rel.File, rel.SHA256, rel.Size = file, digest, size
		}
	}
	if rel.File == "" {
		return updateRelease{}, bad
	}
	return rel, nil
}

func checkRelease(ctx context.Context, platform string) (updateRelease, error) {
	if releaseFiles[platform] == "" {
		return updateRelease{}, errors.New("没有适用于当前系统的更新包")
	}
	key, e := releaseBase64(strings.TrimSpace(releasePublicKey))
	if e != nil || len(key) != ed25519.PublicKeySize {
		return updateRelease{}, errors.New("缺少有效的更新公钥")
	}
	return checkWithClient(ctx, releaseClient(20*time.Second), platform, key, mirrorOrigin())
}

// The mirror is untrusted. Do not follow redirects or spend more than half
// of the caller's remaining deadline there. Signed metadata and archives
// use exactly the same checks as the official GitHub release.
func mirrorUpdateGET(ctx context.Context, client *http.Client, origin, path string, timeout time.Duration, limit int64) ([]byte, error) {
	if origin == "" || parseMirror(origin) != origin {
		return nil, errors.New("更新镜像地址无效")
	}
	if deadline, ok := ctx.Deadline(); ok && time.Until(deadline)/2 < timeout {
		timeout = time.Until(deadline) / 2
	}
	mirror := &http.Client{Transport: client.Transport, Timeout: timeout, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	child, cancel := context.WithTimeout(ctx, timeout)
	defer cancel()
	return releaseGET(child, mirror, origin+path, limit)
}

func checkWithClient(ctx context.Context, client *http.Client, platform string, key ed25519.PublicKey, mirror string) (updateRelease, error) {
	if mirror != "" {
		raw, e := mirrorUpdateGET(ctx, client, mirror, "/update.json", 6*time.Second, maxManifestBytes)
		if e == nil {
			if rel, e := parseSignedRelease(raw, platform, key); e == nil {
				return rel, nil
			}
		}
	}
	b, e := releaseGET(ctx, client, releaseManifest, maxManifestBytes)
	if e != nil {
		return updateRelease{}, e
	}
	return parseSignedRelease(b, platform, key)
}

func validateUpdate(platform string, rel updateRelease) error {
	cmp, err := compareVersions(rel.Version, appVersion)
	if err != nil || cmp <= 0 || rel.File == "" || releaseFiles[platform] != rel.File || !releaseDigestPattern.MatchString(rel.SHA256) || rel.Size <= 0 || rel.Size > maxPackageBytes {
		return errors.New("更新版本或目标平台不匹配")
	}
	return nil
}
func checkPackage(data []byte, rel updateRelease) error {
	if int64(len(data)) != rel.Size || fmt.Sprintf("%x", sha256.Sum256(data)) != rel.SHA256 {
		return errors.New("更新包长度或 SHA-256 校验失败")
	}
	return nil
}

func downloadRelease(ctx context.Context, platform string, rel updateRelease, out io.Writer) error {
	return downloadWithClient(ctx, releaseClient(3*time.Minute), platform, rel, out, mirrorOrigin())
}
func downloadWithClient(ctx context.Context, client *http.Client, platform string, rel updateRelease, out io.Writer, mirror string) error {
	if err := validateUpdate(platform, rel); err != nil {
		return err
	}
	if mirror != "" {
		b, e := mirrorUpdateGET(ctx, client, mirror, "/releases/v"+rel.Version+"/"+rel.File, 90*time.Second, rel.Size)
		if e == nil && checkPackage(b, rel) == nil {
			if _, e := extractRelease(b, platform, rel.Version); e == nil {
				return writeRelease(out, b)
			}
		}
	}
	b, err := releaseGET(ctx, client, releaseRoot+"download/v"+rel.Version+"/"+rel.File, rel.Size)
	if err != nil {
		return err
	}
	if err = checkPackage(b, rel); err != nil {
		return err
	}
	if _, err = extractRelease(b, platform, rel.Version); err != nil {
		return err
	}
	return writeRelease(out, b)
}
func writeRelease(out io.Writer, b []byte) error {
	n, err := out.Write(b)
	if err == nil && n != len(b) {
		return io.ErrShortWrite
	}
	return err
}

func verifiedExecutable(zipFile string, platform string, rel updateRelease) ([]byte, error) {
	if err := validateUpdate(platform, rel); err != nil {
		return nil, err
	}
	info, err := os.Lstat(zipFile)
	if err != nil || !info.Mode().IsRegular() || info.Size() != rel.Size {
		return nil, errors.New("更新包已更改或无法读取")
	}
	file, err := os.Open(zipFile)
	if err != nil {
		return nil, err
	}
	defer file.Close()
	data, err := io.ReadAll(io.LimitReader(file, rel.Size+1))
	if err != nil {
		return nil, err
	}
	if err = checkPackage(data, rel); err != nil {
		return nil, err
	}
	return extractRelease(data, platform, rel.Version)
}
func extractRelease(data []byte, platform, version string) ([]byte, error) {
	archive, err := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	bad := errors.New("更新包内容不符合预期")
	if err != nil || len(archive.File) != 2 {
		return nil, bad
	}
	exe, infoName := "朝夕画历.exe", "使用说明.txt"
	if strings.HasPrefix(platform, "win7-") {
		exe, infoName = "SpringLeaf.exe", "README.txt"
	}
	// Never materialize a path from the ZIP. Read only two fixed regular files.
	limits := map[string]uint64{exe: maxPackageBytes, infoName: 1 << 20}
	var program []byte
	for _, entry := range archive.File {
		limit := limits[entry.Name]
		if limit == 0 || !entry.Mode().IsRegular() || entry.Flags&1 != 0 || entry.UncompressedSize64 == 0 || entry.UncompressedSize64 > limit {
			return nil, bad
		}
		delete(limits, entry.Name)
		rc, e := entry.Open()
		if e != nil {
			return nil, bad
		}
		content, e := io.ReadAll(io.LimitReader(rc, int64(entry.UncompressedSize64)+1))
		rc.Close()
		if e != nil || uint64(len(content)) != entry.UncompressedSize64 {
			return nil, bad
		}
		if entry.Name == exe {
			program = content
		}
	}
	if err := checkReleasePE(program, platform, version); err != nil {
		return nil, err
	}
	return program, nil
}

func checkReleasePE(program []byte, platform, version string) error {
	bad := errors.New("更新程序的架构、版本或系统类型不匹配")
	arch := map[string]uint16{"windows-x64": pe.IMAGE_FILE_MACHINE_AMD64, "win7-x64": pe.IMAGE_FILE_MACHINE_AMD64, "windows-x86": pe.IMAGE_FILE_MACHINE_I386, "win7-x86": pe.IMAGE_FILE_MACHINE_I386, "windows-arm64": pe.IMAGE_FILE_MACHINE_ARM64}
	if len(program) < 64 || string(program[:2]) != "MZ" {
		return bad
	}
	f, err := pe.NewFile(bytes.NewReader(program))
	if err != nil {
		return bad
	}
	defer f.Close()
	if f.Machine != arch[platform] || f.Characteristics&pe.IMAGE_FILE_DLL != 0 || f.Characteristics&pe.IMAGE_FILE_EXECUTABLE_IMAGE == 0 {
		return bad
	}
	switch h := f.OptionalHeader.(type) {
	case *pe.OptionalHeader32:
		if f.Machine != pe.IMAGE_FILE_MACHINE_I386 || h.Subsystem != pe.IMAGE_SUBSYSTEM_WINDOWS_GUI {
			return bad
		}
	case *pe.OptionalHeader64:
		if f.Machine == pe.IMAGE_FILE_MACHINE_I386 || h.Subsystem != pe.IMAGE_SUBSYSTEM_WINDOWS_GUI {
			return bad
		}
	default:
		return bad
	}
	section := f.Section(".rsrc")
	if section == nil || section.Size > 4<<20 {
		return bad
	}
	res, err := section.Data()
	if err != nil {
		return bad
	}
	// The same CPU can have both modern and Windows 7 builds.
	compat := "{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"
	if strings.HasPrefix(platform, "win7-") {
		compat = "{35138b9a-5d96-4fbd-8e2d-a2440225f93a}"
	}
	if !bytes.Contains(res, []byte(compat)) {
		return bad
	}
	for _, field := range []string{"SpringLeaf", version} {
		var wide []byte
		for _, ch := range utf16.Encode([]rune("\x00" + field + "\x00")) {
			wide = append(wide, byte(ch), byte(ch>>8))
		}
		if !bytes.Contains(res, wide) {
			return bad
		}
	}
	return nil
}
