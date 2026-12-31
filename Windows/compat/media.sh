#!/usr/bin/env bash
# In a temporary hosted VM only. Keep evaluation media out of artifacts.
set -euo pipefail
script_dir=$(cd "$(dirname "$0")" && pwd)
source "$script_dir/check.sh" "$1"
echo "Inspecting Microsoft deployment layout"
ls -l /dev/kvm || echo 'KVM device not found'
7z x -y "$iso" 'DS/Templates/IBW/Application Compatibility.xml' 'sources/boot.wim' -oimages > layout.log
7z l "$iso" | awk 'tolower($0) ~ /autounattend|setup.exe$|ibw.exe$|[.]clg$|[.]cmd$|etfsboot.com|[.]wim$/ {if (++n<=30) print}'
python3 "$script_dir/layout.py" 'images/DS/Templates/IBW/Application Compatibility.xml'
wimlib-imagex dir images/sources/boot.wim 2 | awk 'tolower($0) ~ /winpeshl.ini|startnet.cmd|[\/]ibw.exe|[\/]setup.exe|autounattend.xml/ {print}'
