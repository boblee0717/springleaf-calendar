#!/usr/bin/env bash
set -euo pipefail
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_OS" == Linux && "$PWD" == "$GITHUB_WORKSPACE" ]]
script_dir="$GITHUB_WORKSPACE/Windows/compat"
source "$script_dir/check.sh" "$1"
case "$bits" in
    32) gcc=i686-w64-mingw32-gcc; tool=gcc-mingw-w64-i686-win32 ;;
    64) gcc=x86_64-w64-mingw32-gcc; tool=gcc-mingw-w64-x86-64-win32 ;;
esac
sudo apt-get install -y -qq --no-install-recommends qemu-system-x86 genisoimage mtools acl python3-pil ntfs-3g "$tool" > vm-packages.log
if [[ -c /dev/kvm ]]; then sudo setfacl -m "u:$(id -un):rw" /dev/kvm; fi
mkdir -p payload/Leaf "$GITHUB_WORKSPACE/evidence"
cp SpringLeaf.exe payload/Leaf/
"$gcc" -Os -s -municode -mwindows "$script_dir/probe.c" -o payload/Leaf/probe.exe -luser32 -lgdi32 -ladvapi32 -lshell32
file payload/Leaf/*.exe
printf '%s\r\n' '@echo off' 'md C:\Leaf' 'copy /y "%~dp0*.exe" C:\Leaf\' 'cd /d C:\Leaf' 'start "" /wait C:\Leaf\probe.exe' > payload/Leaf/run.cmd
genisoimage -quiet -J -R -V LEAF -o payload.iso payload
ln -s "$iso" setup.iso
7z e "$iso" sources/boot.wim -oinspect > inspect.log
wimlib-imagex dir inspect/boot.wim 2 | awk 'tolower($0) ~ /.*(setupcomponent|international-core|embeddedsetup|setup_31bf).*manifest$|imagex.exe$|winpeshl.ini$/ {if (++n<36)print}'
wimlib-imagex extract inspect/boot.wim 2 Windows/System32/winpeshl.ini --to-stdout | tr -d '\000'

7z x -y "$iso" 'DS/Packages/*' 'DS/Templates/IBW/Application Compatibility.xml' -oimages > media.log
/usr/bin/python3 "$script_dir/answer.py"
truncate -s 1440K answer.img
mformat -i answer.img -f 1440 ::
mcopy -i answer.img Autounattend.xml ::/
truncate -s 32G guest.img
diagnose() {
  for log in err.log act.log; do
    if mcopy -i answer.img "::/$log" "$log"; then
      tr -d '\000' < "$log" | grep -Ei 'error|failed|invalid|unattend|component.*unknown' | tail -16 | cut -c 1-350 || echo 'No error text'
    fi
  done
  local loop
  offset=$(python3 -c 'import struct; f=open("guest.img","rb"); f.seek(454);print(512*struct.unpack("<I",f.read(4))[0])')
  if [[ $offset -gt 0 && $offset -lt 500000000 ]]; then
    loop=$(sudo losetup -f --show -r -o "$offset" guest.img)
    for file in '/leaf-probe.log' '/Windows/Panther/setuperr.log' '/$WINDOWS.~BT/Sources/Panther/setuperr.log' '/Windows/Panther/UnattendGC/setuperr.log' '/Windows/Logs/DISM/dism.log'; do
      if sudo ntfscat -f "$loop" "$file" > diagnostic.log 2>/dev/null; then
        echo "$file"
        if [[ $file == '/leaf-probe.log' ]]; then cp diagnostic.log "$GITHUB_WORKSPACE/evidence/fallback.txt"; fi
        tail -20 diagnostic.log | cut -c 1-240
      fi
    done
    sudo losetup -d "$loop"
  fi
}
if ! /usr/bin/python3 "$script_dir/run-vm.py"; then
    diagnose
    exit 1
fi
