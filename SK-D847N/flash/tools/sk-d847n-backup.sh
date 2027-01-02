#!/bin/sh
# Run INSIDE the SK-D847N ZWRT initramfs as root: sh /tmp/sk-d847n-backup.sh
# Backs up the six read-only factory/calibration partitions by MTD label.
set -eu
OUT=/tmp/sk-d847n-backup
mkdir -p "$OUT"
cp /proc/mtd "$OUT/proc_mtd.txt"
for pair in "boot:boot" "others:others" "parameter tags:parameter_tags" "usercfg:usercfg" "middleware:middleware" "wlan:wlan"; do
    label=${pair%%:*}
    file=${pair#*:}
    dev=$(awk -v l="$label" 'index($0, "\"" l "\"") { sub(":", "", $1); print $1 }' /proc/mtd)
    if [ -z "$dev" ]; then
        echo "ERROR: mtd label '$label' not found in /proc/mtd" >&2
        exit 1
    fi
    echo "Backing up $label (/dev/$dev) -> $OUT/$file.bin"
    dd if="/dev/$dev" of="$OUT/$file.bin" bs=131072 2>"$OUT/$file.dd.log"
done
sync
cd "$OUT"
sha256sum *.bin > SHA256SUMS
ls -l "$OUT"
echo '--- SHA256SUMS ---'
cat "$OUT/SHA256SUMS"
