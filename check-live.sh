#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/ModuleCache
swiftc -swift-version 5 -warnings-as-errors -module-cache-path build/ModuleCache -D INTEGRATION_TEST Sources/{Almanac,Theme,Edition,ArtStore,Print,Desktop,App}.swift Tests/LiveCalendar.swift -o build/live-calendar
build/live-calendar
