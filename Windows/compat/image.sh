# Create a new, blank MBR disk on this ephemeral runner, with one NTFS partition.
truncate -s 32G guest.img
printf 'label: dos\nunit: sectors\n\nstart=2048,type=7,bootable\n' | sfdisk guest.img
loop=$(sudo losetup --show --find --offset 1048576 guest.img)
trap 'sudo losetup -d "$loop"' EXIT
sudo mkntfs -F -Q -L LeafTest -s 512 -p 2048 -H 255 -S 63 "$loop" > format.log
sudo wimlib-imagex apply images/sources/install.wim 1 "$loop" > apply.log
sudo losetup -d "$loop"
trap - EXIT
