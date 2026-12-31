#!/bin/bash
# User-only install. Preserve any existing copy and all current macOS preferences.
set -euo pipefail
cd "$(dirname "$0")"
app="$HOME/Applications/朝夕画历.app"
saver="$HOME/Library/Screen Savers/朝夕画历.saver"
for item in "$app" "$saver"; do
    src="$PWD/dist/$(basename "$item")"
    codesign --verify --deep --strict "$src"
    if [[ -e "$item" || -L "$item" ]]; then
        if [[ -L "$item" ]] || ! diff -qr "$src" "$item"; then
            echo "已保留同名的其他版本，请先移走它再安装。$item" >&2
            exit 1
        fi
    fi
done
for item in "$app" "$saver"; do
    src="$PWD/dist/$(basename "$item")"
    if [[ ! -e "$item" ]]; then
        mkdir -p "$(dirname "$item")"
        ditto "$src" "$item"
    fi
    codesign --verify --deep --strict "$item"
    diff -qr "$src" "$item"
    echo "已核对 $item"
done
echo "已安装。桌面和屏保可在画历窗口中分别启用。"
if [[ "${1:-}" != "--no-open" ]]; then open "$app" --args --preview; fi
