// Command release signs one immutable version manifest. Do not put the
// signing seed or a copy of it in the repository, artifact or CI logs.
package main

import (
	"bytes"
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"log"
	"os"
	"path/filepath"
	"regexp"
	"strings"
)

var assets = map[string]string{
	"macos-arm64":   "SpringLeaf-macOS-arm64.zip",
	"windows-x64":   "SpringLeaf-Windows-x64.zip",
	"windows-x86":   "SpringLeaf-Windows-x86.zip",
	"windows-arm64": "SpringLeaf-Windows-arm64.zip",
	"win7-x64":      "SpringLeaf-Windows7-x64.zip",
	"win7-x86":      "SpringLeaf-Windows7-x86.zip",
}

type artifact struct {
	File   string `json:"file"`
	Size   int64  `json:"size"`
	SHA256 string `json:"sha256"`
}
type manifest struct {
	Version string              `json:"version"`
	Notes   string              `json:"notes"`
	Assets  map[string]artifact `json:"assets"`
}
type envelope struct {
	Payload   []byte `json:"payload"`
	Signature []byte `json:"signature"`
}

func must(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
func require(ok bool, msg string) {
	if !ok {
		log.Fatal(msg)
	}
}
func read(path string) []byte { data, e := os.ReadFile(path); must(e); return data }
func hash(dir, name string) artifact {
	f, err := os.Open(filepath.Join(dir, name))
	must(err)
	defer f.Close()
	h := sha256.New()
	size, err := io.Copy(h, io.LimitReader(f, (128<<20)+1))
	must(err)
	require(size > 0 && size <= 128<<20, "package outside size limits")
	return artifact{name, size, hex.EncodeToString(h.Sum(nil))}
}
func publicBytes(key ed25519.PublicKey) []byte {
	return []byte(base64.StdEncoding.EncodeToString(key) + "\n")
}
func create(seedPath string) {
	for _, p := range []string{seedPath, "Resources/UpdateKey.txt", "Windows/data/UpdateKey.txt"} {
		_, e := os.Lstat(p)
		require(os.IsNotExist(e), "refusing to replace a key")
	}
	pub, priv, err := ed25519.GenerateKey(rand.Reader)
	must(err)
	must(os.MkdirAll(filepath.Dir(seedPath), 0700))
	f, err := os.OpenFile(seedPath, os.O_CREATE|os.O_WRONLY|os.O_EXCL, 0600)
	must(err)
	_, err = f.Write(priv.Seed())
	must(err)
	must(f.Sync())
	must(f.Close())
	require(bytes.Equal(read(seedPath), priv.Seed()), "signing key readback failed")
	for _, p := range []string{"Resources/UpdateKey.txt", "Windows/data/UpdateKey.txt"} {
		must(os.WriteFile(p, publicBytes(pub), 0644))
	}
	fmt.Println("Initialized public update trust anchor for both clients")
}
func verify(dir string, pub ed25519.PublicKey) {
	var signed envelope
	must(json.Unmarshal(read(filepath.Join(dir, "update.json")), &signed))
	require(ed25519.Verify(pub, signed.Payload, signed.Signature), "signature mismatch")
	var m manifest
	must(json.Unmarshal(signed.Payload, &m))
	require(len(m.Assets) == len(assets), "missing platforms")
	for k, name := range assets {
		require(m.Assets[k] == hash(dir, name), "release mismatch for "+k)
	}
	fmt.Println("PASS signed manifest", m.Version, len(m.Assets), "packages")
}
func main() {
	initKey := flag.Bool("init", false, "one-time setup for a new fork only")
	verifyOnly := flag.Bool("verify", false, "check manifest and packages without private key")
	dir := flag.String("dir", "", "directory with all six ZIPs")
	version := flag.String("version", "", "three-component numeric version")
	notes := flag.String("notes", "", "path to plain-text notes")
	flag.Parse()
	home, err := os.UserHomeDir()
	must(err)
	seed := filepath.Join(home, ".config", "springleaf-calendar", "release-signing.key")
	if *initKey {
		create(seed)
		return
	}
	require(*dir != "", "missing -dir")
	anchor := read("Resources/UpdateKey.txt")
	require(bytes.Equal(anchor, read("Windows/data/UpdateKey.txt")), "platform keys differ")
	pub, err := base64.StdEncoding.DecodeString(strings.TrimSpace(string(anchor)))
	must(err)
	require(len(pub) == ed25519.PublicKeySize, "invalid update public key")
	if *verifyOnly {
		verify(*dir, pub)
		return
	}
	require(regexp.MustCompile(`^(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})$`).MatchString(*version), "invalid -version")
	m := manifest{*version, strings.TrimSpace(string(read(*notes))), make(map[string]artifact)}
	require(len(m.Notes) > 0 && len(m.Notes) <= 2048, "notes must have 1..2048 bytes")
	for k, name := range assets {
		m.Assets[k] = hash(*dir, name)
	}
	attrs, err := os.Lstat(seed)
	must(err)
	require(attrs.Mode().IsRegular() && attrs.Mode().Perm()&0077 == 0 && attrs.Size() == 32, "invalid signing key permissions or size")
	key := ed25519.NewKeyFromSeed(read(seed))
	require(bytes.Equal(anchor, publicBytes(key.Public().(ed25519.PublicKey))), "wrong signing key")
	msg, err := json.Marshal(m)
	must(err)
	encoded, err := json.Marshal(envelope{msg, ed25519.Sign(key, msg)})
	must(err)
	require(len(encoded) < 128<<10, "manifest too large")
	dest := filepath.Join(*dir, "update.json")
	must(os.WriteFile(dest, append(encoded, '\n'), 0644))
	verify(*dir, pub)
}
