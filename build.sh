#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build dist
stage=$(mktemp -d "$PWD/build/bundles.XXXXXX")
app="$stage/朝夕画历.app"
saver="$stage/朝夕画历.saver"
arch=$(uname -m)
flags=(-target "${arch}-apple-macosx14.0" -module-cache-path "$PWD/build/ModuleCache" -swift-version 5 -O -warnings-as-errors)
shared=(Sources/Mirror.swift Sources/ArtStore.swift Sources/Almanac.swift Sources/Theme.swift Sources/Edition.swift Sources/Print.swift)
mkdir -p "$saver/Contents/MacOS" "$saver/Contents/Resources"
cp Resources/Saver.plist "$saver/Contents/Info.plist"
cp -R Resources/Art Resources/gallery.json Resources/songs.json Resources/quotes.json Resources/Sources.md "$saver/Contents/Resources/"
swiftc "${flags[@]}" -parse-as-library -whole-module-optimization -emit-object -module-name SpringLeafSaver "${shared[@]}" Sources/Saver.swift -o build/Saver.o
swiftc "${flags[@]}" -Xlinker -bundle -framework ScreenSaver -framework AppKit build/Saver.o -o "$saver/Contents/MacOS/SpringLeafSaver"
swiftc "${flags[@]}" "${shared[@]}" Tests/Render.swift -o build/render
build/render 2026-12-31 180 116 "$saver/Contents/Resources/thumbnail.png" saver
build/render 2026-12-31 360 232 "$saver/Contents/Resources/thumbnail@2x.png" saver
codesign --force --sign - "$saver"
codesign --verify --deep --strict "$saver"
clang -Wall -Wextra -Werror -fobjc-arc -framework ScreenSaver -framework AppKit Tests/SaverHost.m -o build/SaverHost
if [[ "${1:-}" != "--saver-only" ]]; then
    mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
    cp Resources/App.plist "$app/Contents/Info.plist"
    cp Resources/AppIcon.icns Resources/OfficialAccount.png Resources/UpdateKey.txt "$app/Contents/Resources/"
    cp -R "$saver" "$app/Contents/Resources/"
    swiftc "${flags[@]}" "${shared[@]}" Sources/Desktop.swift Sources/Update*.swift Sources/App.swift -o "$app/Contents/MacOS/SpringLeaf"
    codesign --force --sign - "$app"
    codesign --verify --deep --strict "$app"
fi
# Keep replaced bundles in build/ so tests never pick up stale resources.
for item in "$stage"/*; do
    name=$(basename "$item")
    if [[ -e "dist/$name" ]]; then mv "dist/$name" "$stage/old-$name"; fi
    mv "$item" "dist/$name"
done
