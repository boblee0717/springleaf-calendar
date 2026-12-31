#!/usr/bin/env bash
# Only evaluate the original release against Microsoft's published SP1 components.
# Keep the Microsoft media and all derived binaries on the temporary build host.
set -euo pipefail
export bits=$1
case "$bits" in
  32) arch=x86; count=5; last=477352322; sha=58a8ee6fb0052fab52ab3610974a38501e121537d293707d10a827f51c9457a3 ;;
  64) arch=x64; count=7; last=105101057; sha=07bc75483ea6a4d3a482251d4dfca15a56df334e9740bc0208b333455a3138cf ;;
  *) exit 1 ;;
esac
cd "$RUNNER_TEMP"
df -h .
if test -r /dev/kvm && test -w /dev/kvm; then echo 'KVM available'; fi
url="https://github.com/boblee0717/springleaf-calendar/releases/download/v2.3.2/SpringLeaf-Windows7-$arch.zip"
curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 "$url" -o package.zip
echo "$sha  package.zip" | sha256sum -c -
unzip -j package.zip '*SpringLeaf.exe'
file SpringLeaf.exe
export base="https://download.microsoft.com/download/1/b/5/1b5fde63-da91-4a22-a320-91e002de1326/Standard_7SP1_${bits}bit/Standard%207%20SP1%20${bits}bit%20IBW"
# https://www.microsoft.com/en-us/download/details.aspx?id=11887
fetch_volume() {
  local n=$1 ext=rar
  if [[ $n == 1 ]]; then ext=exe; fi
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 --connect-timeout 15 --max-time 260 "$base.part$n.$ext" -o "ibw.part$n.$ext"
}
export -f fetch_volume
seq 1 "$count" | xargs -P 3 -n1 bash -ec 'fetch_volume "$1"' _
for i in $(seq 1 "$count"); do
  want=500000000
  if [[ $i == "$count" ]]; then want=$last; fi
  [[ $(stat -c %s ibw.part"$i".*) == "$want" ]]
done
sudo apt-get update -qq
sudo apt-get install -y -qq --no-install-recommends unrar wimtools cabextract python3-pefile > packages.log
unrar x -idq -o- ibw.part1.exe
mapfile -t images < <(find . -iname '*.iso')
test "${#images[@]}" = 1
iso="${images[0]}"
if [[ "$bits" == 32 ]]; then
  media=befb9372bb6b71e0e062c2a3e3c1a12a45b113c0be1b4a6c1c0122e48e4cd1b0
else
  media=a371d165c6f6e6012ba6f01942abb252e613fad454557fc32e48f0130e0934ec
fi
echo "$media  $iso" | sha256sum -c -
7z x -y "$iso" 'sources/install.wim' 'DS/Packages/FeaturePack/*' 'DS/Packages/Driver/*' -oimages > extract.log
wimlib-imagex info images/sources/install.wim 1 > info.txt
grep -Ei 'Name:|Architecture:|Service Pack Build|Build:|Index:' info.txt
grep -Eq '^Build:[[:space:]]+7601$' info.txt
grep -Eq '^Name:[[:space:]]+Windows Embedded Standard 7$' info.txt
wimlib-imagex extract images/sources/install.wim 1 Windows/System32 --dest-dir=base --no-acls > wim.log
find base -iname advapi32.dll -exec file {} \;
/usr/bin/python3 "$GITHUB_WORKSPACE/Windows/compat/verify.py"
