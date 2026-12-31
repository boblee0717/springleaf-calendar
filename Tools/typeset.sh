#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/ModuleCache Windows/.work/cache
swiftc -O -module-cache-path build/ModuleCache Sources/{Mirror,ArtStore,Almanac,Theme,Edition,Print}.swift Tools/Typeset.swift -o build/typeset
build/typeset
cd Windows
GOCACHE="$PWD/.work/cache" go run ./internal/compacttext -source ../build/layers -out data/text
