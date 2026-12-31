#!/bin/bash
# GO120 should point to the official go1.20.14 executable on the build host.
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
unset GOOS GOARCH GOROOT GOFLAGS
export GOENV=off GOWORK=off GOPROXY=off CGO_ENABLED=0
go120="${GO120:-$root/.work/win7-toolchain/go/bin/go}"
if [[ ! -x "$go120" ]] || [[ "$("$go120" env GOVERSION)" != go1.20.14 ]]; then
    echo "Set GO120 to an absolute path to the official Go 1.20.14 binary." >&2
    exit 1
fi
export GOROOT="$("$go120" env GOROOT)"
go120="$GOROOT/bin/go"
mkdir -p .work/cache7 dist
export GOCACHE="$root/.work/cache7" GOTMPDIR="$root/.work" TMPDIR="$root/.work"
export GOFLAGS="-buildvcs=false -tags=win7 -modfile=win7.mod"
# Isolate .syso resources so the modern build never picks up a Win7 manifest.
stage=$(mktemp -d "$root/.work/win7.XXXXXX")
mkdir -p "$stage/Windows" "$stage/Resources"
cp ../Resources/{quotes,songs}.json "$stage/Resources/"
cp -R data internal *.go go.mod win7.mod WIN7.md "$stage/Windows/"
cd "$stage/Windows"
"$go120" run ./internal/winres -win7 -icons "$root/../Tools/Leaf.iconset"
"$go120" test -count=1 ./...
for arch in amd64 386; do
    folder=win7-x64
    if [[ "$arch" == 386 ]]; then folder=win7-x86; fi
    mkdir -p "dist/$folder"
    (
        export GOOS=windows GOARCH="$arch" GOAMD64=v1 GO386=softfloat
        "$go120" vet ./...
        "$go120" test -c -o "$stage/test-$arch.exe" .
        "$go120" build -trimpath -ldflags='-H=windowsgui -s -w' -o "dist/$folder/SpringLeaf.exe" .
    )
done
"$go120" run ./internal/pack -win7
cp dist/SpringLeaf-Windows7-*.zip "$root/dist/"
