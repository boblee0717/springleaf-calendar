#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
app="dist/朝夕画历.app"
saver="dist/朝夕画历.saver"
plutil -lint "$app/Contents/Info.plist" "$saver/Contents/Info.plist"
codesign --verify --strict --deep "$app"
codesign --verify --strict --deep "$saver"
diff -qr "$saver" "$app/Contents/Resources/朝夕画历.saver"
for file in gallery.json songs.json quotes.json; do
    cmp "Resources/$file" "$saver/Contents/Resources/$file"
done
swiftc -swift-version 5 -warnings-as-errors -O -module-cache-path build/ModuleCache Sources/Mirror.swift Sources/ArtStore.swift Tests/ArtStoreTests.swift -o build/test-art
build/test-art
swiftc -swift-version 5 -warnings-as-errors -module-cache-path build/ModuleCache -D INTEGRATION_TEST Sources/{Mirror,Almanac,Theme,Edition,ArtStore,Print,Desktop,App}.swift Sources/Update*.swift Tests/AutomaticCalendar.swift -o build/test-automatic
build/test-automatic
diff -qr Resources/Art "$saver/Contents/Resources/Art"
swiftc -target "$(uname -m)-apple-macosx14.0" -module-cache-path build/ModuleCache -swift-version 5 -warnings-as-errors -g Sources/{Mirror,ArtStore,Almanac,Theme,Edition,Print,Desktop}.swift Tests/Checks.swift -o build/check
build/check
mkdir -p build/previews
build/SaverHost "$saver" build/previews/screen-saver.png 1280 720
build/SaverHost "$saver" build/macbook.png 1512 982
build/render 2026-12-31 3840 2160 build/previews/2026-12-31-4K.jpg
build/render 2027-01-01 3840 2160 build/previews/2027-01-01-4K.jpg
build/render 2026-12-31 1280 720 build/previews/today.jpg
build/render 2027-01-01 1280 720 build/previews/new-year.jpg
build/render 2026-12-31 390 844 build/previews/portrait.jpg
build/render 2026-12-31 1450 610 build/previews/ultrawide.jpg
swiftc -module-cache-path build/ModuleCache -O Tools/CompareFrame.swift -o build/framecheck
swiftc -module-cache-path build/ModuleCache Sources/{Mirror,Almanac,Theme,ArtStore}.swift Tools/ThemeProbe.swift -o build/themeprobe
swiftc -swift-version 5 -warnings-as-errors -module-cache-path build/ModuleCache Sources/{Mirror,UpdateNetwork}.swift Tests/UpdateNetworkTests.swift -o build/update-net-tests
build/update-net-tests
swiftc -swift-version 5 -warnings-as-errors -module-cache-path build/ModuleCache Sources/{Mirror,UpdateNetwork,UpdateInstaller}.swift Tests/UpdateInstallerTests.swift -o build/check-update-install
build/check-update-install
cmp Resources/UpdateKey.txt Windows/data/UpdateKey.txt
cmp Resources/UpdateKey.txt "$app/Contents/Resources/UpdateKey.txt"

cmp Resources/OfficialAccount.png Windows/data/OfficialAccount.png
cmp Resources/OfficialAccount.png "$app/Contents/Resources/OfficialAccount.png"
