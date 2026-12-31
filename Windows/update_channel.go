package main

import (
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
	"time"
)

const appVersion = "2.3.2"

func updatePlatform(arch string, legacy bool, major, minor uint32) string {
	if legacy {
		if major < 6 || major == 6 && minor < 1 {
			return ""
		}
		switch arch {
		case "386":
			return "win7-x86"
		case "amd64":
			return "win7-x64"
		}
		return ""
	}
	if major < 10 {
		return ""
	}
	switch arch {
	case "386":
		return "windows-x86"
	case "amd64":
		return "windows-x64"
	case "arm64":
		return "windows-arm64"
	}
	return ""
}

// Only a reminder is cached, never a trusted download URL or manifest.
// Downloading requires a fresh verified release in this process.
type updateReminder struct {
	Day    string
	Latest string
}

func loadReminder(dir string, day time.Time) updateReminder {
	f, err := os.Open(filepath.Join(dir, "last-check.json"))
	if err != nil {
		return updateReminder{}
	}
	defer f.Close()
	var r updateReminder
	if json.NewDecoder(io.LimitReader(f, 1024)).Decode(&r) != nil || r.Day != day.Format(time.DateOnly) {
		return updateReminder{}
	}
	if cmp, e := compareVersions(r.Latest, appVersion); e != nil || cmp < 0 {
		r.Latest = ""
	}
	return r
}
func (r updateReminder) persist(dir string) error {
	if err := os.MkdirAll(dir, 0700); err != nil {
		return err
	}
	return saveAtomic(filepath.Join(dir, "last-check.json"), func(w io.Writer) error { return json.NewEncoder(w).Encode(r) })
}

type updateOutcome struct {
	release   updateRelease
	err       error
	archive   string
	installed bool
}

// Keep a verified package accessible if its directory is read-only or locked.
// Neither an archive member name nor a process argument determines the target.
func stageDownload(ctx context.Context, dir, platform string, rel updateRelease) (string, []byte, error) {
	if cmp, err := compareVersions(rel.Version, appVersion); err != nil || cmp <= 0 || filepath.Base(rel.File) != rel.File || strings.ContainsAny(rel.File, "/\\:") || !strings.HasSuffix(rel.File, ".zip") {
		return "", nil, errors.New("更新包版本或文件名无效")
	}
	if err := os.MkdirAll(dir, 0700); err != nil {
		return "", nil, err
	}
	tmp, err := os.MkdirTemp(dir, "release-")
	if err != nil {
		return "", nil, err
	}
	zipPath := filepath.Join(tmp, rel.File)
	err = saveAtomic(zipPath, func(w io.Writer) error { return downloadRelease(ctx, platform, rel, w) })
	if err != nil {
		os.Remove(tmp)
		return "", nil, err
	}
	code, err := verifiedExecutable(zipPath, platform, rel)
	if err != nil || len(code) == 0 {
		os.Remove(zipPath)
		os.Remove(tmp)
		if err == nil {
			err = errors.New("安装包内没有可用程序")
		}
		return "", nil, err
	}
	return zipPath, code, nil
}

type updateHash = [sha256.Size]byte

func fileIdentity(path string) (updateHash, error) {
	var digest updateHash
	st, e := os.Lstat(path)
	if e != nil {
		return digest, e
	}
	if !st.Mode().IsRegular() || st.Size() <= 0 || st.Size() > 256<<20 {
		return digest, errors.New("文件类型或大小不符合要求")
	}
	f, e := os.Open(path)
	if e != nil {
		return digest, e
	}
	defer f.Close()
	h := sha256.New()
	n, e := io.Copy(h, io.LimitReader(f, st.Size()+1))
	if e != nil || n != st.Size() {
		return digest, errors.New("无法读取程序文件")
	}
	copy(digest[:], h.Sum(nil))
	return digest, nil
}

type updateSlot struct {
	live, staging, previous string
	moved, placed           bool
}
type updateMove func(string, string) error

// A unique staging directory on the same volume avoids cross-volume moves.
// A previous executable that Windows still has mapped is left as a backup.
func (slot *updateSlot) cleanup() {
	if slot.moved {
		return
	} // Never discard a backup needed after failed rollback.
	os.Remove(slot.staging)
	os.Remove(filepath.Dir(slot.staging))
}
func (slot *updateSlot) revert(move updateMove) error {
	if slot.placed {
		if err := move(slot.live, slot.staging); err != nil {
			return err
		}
		slot.placed = false
	}
	if slot.moved {
		if err := move(slot.previous, slot.live); err != nil {
			return err
		}
		slot.moved = false
	}
	return nil
}

// Called only on the private UI approval path. The caller supplies the running
// executable and its original digest. No path comes from a command line flag.
func replaceApplication(live, installedSaver string, old updateHash, code []byte, move updateMove, restart func() error) (result error) {
	if !strings.EqualFold(filepath.Ext(live), ".exe") || len(code) == 0 {
		return errors.New("无效的本机应用")
	}
	target := sha256.Sum256(code)
	if target == old {
		return errors.New("更新程序与当前版本相同")
	}
	slots := []updateSlot{{live: live}}
	// .scr is a byte-for-byte copy made by our built-in Install button.
	// A different file, including a custom / unrelated screen saver, is left untouched.
	if existing, e := fileIdentity(installedSaver); e == nil && existing == old && strings.EqualFold(filepath.Ext(installedSaver), ".scr") {
		slots = append(slots, updateSlot{live: installedSaver})
	}
	defer func() {
		if result != nil {
			for i := len(slots) - 1; i >= 0; i-- {
				if err := slots[i].revert(move); err != nil {
					result = fmt.Errorf("%w。自动还原失败，已保留备份 %s：%v", result, slots[i].previous, err)
				}
			}
		}
		for i := range slots {
			slot := &slots[i]
			if slot.staging == "" {
				continue
			}
			if result == nil && os.Remove(slot.previous) == nil {
				slot.moved = false
			}
			slot.cleanup()
		}
	}()
	for i := range slots {
		slot := &slots[i]
		folder, err := os.MkdirTemp(filepath.Dir(slot.live), ".SpringLeaf-update-")
		if err != nil {
			return err
		}
		slot.staging = filepath.Join(folder, "candidate.bin")
		slot.previous = filepath.Join(folder, "previous.bin")
		if err = os.WriteFile(slot.staging, code, 0700); err != nil {
			return err
		}
		if got, e := fileIdentity(slot.staging); e != nil || got != target {
			return errors.New("更新副本校验失败")
		}
	}
	for i := range slots {
		slot := &slots[i]
		if current, e := fileIdentity(slot.live); e != nil || current != old {
			return errors.New("原程序已发生变化，未覆盖")
		}
		if err := move(slot.live, slot.previous); err != nil {
			return err
		}
		slot.moved = true
		if err := move(slot.staging, slot.live); err != nil {
			return err
		}
		slot.placed = true
		if got, e := fileIdentity(slot.live); e != nil || got != target {
			return errors.New("安装后的程序校验失败")
		}
	}
	return restart()
}
