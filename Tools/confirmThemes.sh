#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export SPRINGLEAF_THEME_TEST=1
trap 'build/themeprobe clear' EXIT
saver="${1:-dist/朝夕画历.saver}"
for theme in mao jay; do
  [ "$(build/themeprobe "$theme")" = "$theme" ]
  [ "$(build/themeprobe read)" = "$theme" ]
  build/SaverHost "$saver" "build/active-$theme.png" 1280 720
  datekey=$(date "+%Y-%m-%d")
  build/render "$datekey" 1280 720 "build/reference-$theme.png" saver "$theme"
  build/framecheck "build/active-$theme.png" "build/reference-$theme.png"
done
if cmp -s build/active-mao.png build/active-jay.png; then exit 1; fi
[ "$(build/themeprobe clear)" = mao ]
echo "PASS shared defaults / two independent screensaver sessions, decoded RGB comparison"
