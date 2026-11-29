#!/usr/bin/env bash
# The Prefetch folder of the Windows 10 desktop in DFIR Madness's "The Stolen
# Szechuan Sauce" case (DESKTOP-SDN1RPT, C:\Windows\Prefetch: 197 .pf files
# and 8 other files), for the PoCs that need a real host's Prefetch folder.
# Run through `./bench.sh prepare szechuan-prefetch`, which runs it in Docker.
#
# The disk image is published as one 6.8 GB ZIP of four E01 segments. It is
# read as a stream (streamunzip.py), so only the segments are written, and
# the MD5 the case page lists for the ZIP is checked. The folder is taken with
# The Sleuth Kit (fls/icat) from the NTFS partition, and the segments are
# deleted again:
#   data/raw/szechuan-prefetch/hashes.txt     the ZIP's and each segment's hashes
#   data/evidence/szechuan-prefetch/Prefetch/ the extracted folder
set -euo pipefail
cd "$(dirname "$0")/../.."

URL=https://dfirmadness.com/case001/DESKTOP-E01.zip
ZIP_MD5=71c5c3509331f472abcdf81eb6efff07
# sha256 of `LC_ALL=C sha256sum *` run inside the extracted Prefetch folder
LIST_SHA256=3fb552af1ed287eb62093c16a7ba01f8860e1b4483a26adeef04aad740beded2
IMG=20200918_0417_DESKTOP-SDN1RPT.E01
NTFS_OFFSET=239616   # sectors: the "Basic data partition" in mmls
PREFETCH_INODE=81115 # C:\Windows\Prefetch (fls of C:\Windows, inode 1532)

RAW=data/raw/szechuan-prefetch
EVD=data/evidence/szechuan-prefetch
mkdir -p "$RAW" "$EVD"
touch "$EVD/.preparing"

list_sha() { (cd "$1" && LC_ALL=C sha256sum -- * | sha256sum | cut -d' ' -f1); }

if [ -d "$EVD/Prefetch" ] && [ "$(list_sha "$EVD/Prefetch")" = "$LIST_SHA256" ]; then
    echo "ok   Prefetch folder already extracted"
else
    seg="$RAW/segments"
    rm -rf "$seg" "$EVD/Prefetch.part"
    curl -fsSL --retry 3 "$URL" | python3 datasets/szechuan-prefetch/streamunzip.py "$seg" > "$RAW/hashes.txt"
    got=$(awk '/\(archive\)/ {print $3}' "$RAW/hashes.txt")
    if [ "$got" != "$ZIP_MD5" ]; then
        rm -rf "$seg"
        echo "MD5 mismatch for $URL: $got (expected $ZIP_MD5); run prepare again" >&2; exit 1
    fi
    echo "ok   $URL (MD5 $got, as the case page lists)"
    mkdir -p "$EVD/Prefetch.part"
    # Allocated regular files only (deleted entries are left out).
    fls -o "$NTFS_OFFSET" "$seg/$IMG" "$PREFETCH_INODE" | grep '^r/r ' | grep -v '(deleted)' |
        while IFS=$'\t' read -r head name; do
            ino=$(echo "$head" | awk '{print $2}' | tr -d ':')
            icat -o "$NTFS_OFFSET" "$seg/$IMG" "$ino" > "$EVD/Prefetch.part/$name"
        done
    rm -rf "$seg" "$EVD/Prefetch"
    mv "$EVD/Prefetch.part" "$EVD/Prefetch"
    got=$(list_sha "$EVD/Prefetch")
    if [ "$got" != "$LIST_SHA256" ]; then
        echo "extracted Prefetch folder differs: list sha256 $got (expected $LIST_SHA256)" >&2; exit 1
    fi
fi
echo "ok   $(find "$EVD/Prefetch" -name '*.pf' | wc -l) .pf files in $EVD/Prefetch"
rm -f "$EVD/.preparing"
