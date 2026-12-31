#!/usr/bin/env python3
"""Prepare an offline, allow-listed SpringLeaf mirror. No remote operations."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
VERSION = r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}"
ART = re.compile(r"https://raw\.githubusercontent\.com/boblee0717/springleaf-calendar/([0-9a-f]{40})/art/")
PACKAGES = {
    "macos-arm64": "SpringLeaf-macOS-arm64.zip",
    "windows-x64": "SpringLeaf-Windows-x64.zip",
    "windows-x86": "SpringLeaf-Windows-x86.zip",
    "windows-arm64": "SpringLeaf-Windows-arm64.zip",
    "win7-x64": "SpringLeaf-Windows7-x64.zip",
    "win7-x86": "SpringLeaf-Windows7-x86.zip",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def regular(path):
    require(not path.is_symlink() and path.is_file(), f"需要普通文件 {path}")
    return path


def verify_file(path, size, digest):
    require(regular(path).stat().st_size == size, f"长度不符 {path}")
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    require(h.hexdigest() == digest, f"摘要不符 {path.name}")


def folder(parent, name):
    directory = parent / name
    directory.mkdir(mode=0o755, exist_ok=True)
    require(not directory.is_symlink() and directory.is_dir(), f"目标目录异常 {directory}")
    return directory


def publish(source, destination, size, digest, staging):
    # Never replace a versioned file with different bytes. The staging area
    # is on the same filesystem, outside the web server's allowed paths.
    verify_file(source, size, digest)
    if destination.exists() or destination.is_symlink():
        verify_file(destination, size, digest)
        return
    temporary = staging / "download"
    shutil.copyfile(source, temporary)
    verify_file(temporary, size, digest)
    temporary.chmod(0o644)
    os.link(temporary, destination)
    temporary.unlink()


def parse_version(data):
    envelope = json.loads(data)
    payload = json.loads(base64.b64decode(envelope["payload"], validate=True))
    version = payload["version"]
    require(re.fullmatch(VERSION, version), "版本号格式错误")
    assets = payload["assets"]
    require(set(assets) == set(PACKAGES), "平台清单不完整")
    for key, name in PACKAGES.items():
        require(assets[key]["file"] == name, f"包名不符 {key}")
    return version, assets


def release_snapshot(release, staging):
    # Verify an immutable working copy. Never use an untrusted artifact name
    # as a source or destination path, even before the signature check.
    for name in ["update.json", *PACKAGES.values()]:
        src = regular(release / name)
        limit = (128 << 10) if name == "update.json" else (128 << 20)
        require(0 < src.stat().st_size <= limit, f"文件大小无效 {name}")
        shutil.copyfile(src, staging / name)
    subprocess.run([str(PROJECT / "build/manifest"), "-verify", "-dir", str(staging)],
                   cwd=PROJECT, check=True)
    return parse_version((staging / "update.json").read_bytes())


def prepare(art_dir, release_dir, out):
    gallery = json.loads((PROJECT / "Resources/gallery.json").read_bytes())
    match = ART.fullmatch(gallery["baseURL"])
    require(match and len(gallery["items"]) == 395, "图库版本或条目数错误")
    commit = match.group(1)
    require(".." not in out.parts and not any(p.is_symlink() for p in [out, *out.parents]),
            "请指定不含 .. 或软链接的独立输出目录")
    root = out.resolve()
    for src in (art_dir, release_dir):
        if src is not None:
            src = src.resolve(strict=True)
            require(root != src and root not in src.parents and src not in root.parents,
                    "输入、输出目录不能重叠")
    root.mkdir(mode=0o755, parents=True, exist_ok=True)
    for item in root.iterdir():
        require(item.name in {"art", "releases", "update.json"} and not item.is_symlink(),
                f"拒绝在非专用目录发布，发现 {item.name}")
    with tempfile.TemporaryDirectory(prefix=".staging-", dir=root) as tmp:
        staging = Path(tmp)
        if release_dir is not None:
            version, assets = release_snapshot(release_dir, staging)
            index = root / "update.json"
            if index.exists():
                old = regular(index).read_bytes()
                previous, _ = parse_version(old)
                require(tuple(map(int, previous.split("."))) <= tuple(map(int, version.split("."))),
                        "拒绝将更新清单回退到旧版本")
                require(previous != version or old == (staging / "update.json").read_bytes(),
                        "同版本更新清单与现有内容不同")
        target = folder(folder(root, "art"), commit)
        for key, info in gallery["items"].items():
            require(re.fullmatch(r"[A-Za-z0-9_-]{1,100}", key), "插画标识无效")
            name = key + ".jpg"
            publish(art_dir / name, target / name, info["bytes"], info["sha256"], staging)
        print(f"PASS {len(gallery['items'])} JPEGs, art/{commit}/")
        if release_dir is not None:
            target = folder(folder(root, "releases"), "v" + version)
            for key, name in PACKAGES.items():
                record = assets[key]
                publish(staging / name, target / name, record["size"], record["sha256"], staging)
            fresh = staging / "update.json"
            data = fresh.read_bytes()
            fresh.chmod(0o644)
            os.replace(fresh, index)
            require(index.read_bytes() == data, "更新清单回读失败")
            print(f"PASS {len(assets)} packages, releases/v{version}/ and update.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--art-dir", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--release-dir", type=Path)
    mode.add_argument("--art-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        prepare(args.art_dir, args.release_dir, args.output)
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"镜像准备失败，{exc}\n")
