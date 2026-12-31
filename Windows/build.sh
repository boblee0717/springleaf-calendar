#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ -s pages.go ]] || { echo '缺少 pages.go，无法生成画历。' >&2; exit 1; }

# Keep compilation and test scratch space inside the ignored work directory.
mkdir -p .work/cache
work="$PWD/.work"
if command -v cygpath >/dev/null; then work=$(cygpath -m "$work"); fi
unset GOOS GOARCH
export CGO_ENABLED=0 GOCACHE="$work/cache" GOTMPDIR="$work" TMPDIR="$work"
export GOFLAGS="${GOFLAGS:-} -buildvcs=false"

# Resource objects are regenerated for the Go linker on every clean checkout.
go run ./internal/winres -icons ../Tools/Leaf.iconset
go test -count=1 ./...
for architecture in amd64 386 arm64; do
    case "$architecture" in
        amd64) folder=x64 ;;
        386) folder=x86 ;;
        arm64) folder=arm64 ;;
    esac
    mkdir -p "dist/$folder"
    (
        export GOOS=windows GOARCH="$architecture"
        go vet ./...
        go build -trimpath -ldflags='-H=windowsgui -s -w' -o "dist/$folder/朝夕画历.exe" .
    )
done
# The user can install the screen saver from inside the application.
go run ./internal/pack
