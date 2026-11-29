#!/usr/bin/env bash
# The two memory images of DFIR Madness's "The Stolen Szechuan Sauce" case
# and the Volatility 3 symbol tables that read them offline.
# Run through `./bench.sh prepare szechuan-memory`, which runs it in Docker:
#   data/evidence/szechuan-memory/citadeldc01.mem       DC01, Windows Server 2012 R2 (build 9600) x64, 2 GiB
#   data/evidence/szechuan-memory/DESKTOP-SDN1RPT.mem   DESKTOP-SDN1RPT, Windows 10 (build 19041) x64, 2 GiB
#   data/evidence/szechuan-memory/symbols/windows.zip   the Volatility Foundation's Windows symbol pack (covers DC01)
#   data/evidence/szechuan-memory/symbols/windows/ntkrnlmp.pdb/81BC5C377C525081645F9958F209C527-1.json.xz
#       the desktop's kernel, which the pack lacks: made here with volatility3's
#       pdbconv from Microsoft's public ntkrnlmp.pdb, downloaded once
#   data/raw/szechuan-memory/ntkrnlmp.pdb
# The ZIPs' MD5 values are the ones the case page lists; they are deleted
# once the image inside has been checked. PoCs read these offline: nothing
# here is fetched while a PoC runs.
set -euo pipefail
cd "$(dirname "$0")/../.."

RAW=data/raw/szechuan-memory
EVD=data/evidence/szechuan-memory
mkdir -p "$RAW" "$EVD/symbols/windows/ntkrnlmp.pdb"
touch "$EVD/.preparing"

fetch() { # url dest
    [ -f "$2" ] && return 0
    curl -fL --retry 3 -C - -o "$2.part" "$1"
    mv "$2.part" "$2"
}
check() { # file sha256 algo
    local got
    got=$("${3:-sha256}sum" "$1" | cut -d' ' -f1)
    if [ "$got" != "$2" ]; then
        rm -f "$1"
        echo "${3:-sha256} mismatch for $1: $got (expected $2); removed it, run prepare again" >&2; exit 1
    fi
}

# zip URL, zip MD5 (case page), image name, image sha256
while read -r url md5 img sha; do
    if [ -f "$EVD/$img" ]; then
        check "$EVD/$img" "$sha"
    else
        zip="$RAW/$(basename "$url")"
        fetch "$url" "$zip"
        check "$zip" "$md5" md5
        unzip -o -q "$zip" "$img" -d "$EVD"
        check "$EVD/$img" "$sha"
        rm -f "$zip"
    fi
    echo "ok   $img"
done <<'FILES'
https://dfirmadness.com/case001/DC01-memory.zip 64a4e2cb47138084a5c2878066b2d7b1 citadeldc01.mem 8079a7459b1739caf7d4fbf6dde5eb0ae7a9d24dbde657debf4d5202c8dc6b62
https://dfirmadness.com/case001/DESKTOP-SDN1RPT-memory.zip cf31e2635c77811aaa1bb04a92a721e2 DESKTOP-SDN1RPT.mem ac6ee0e8c273103b94d776f54192d2c6acf8303aabbd6a199254030c69f667c3
FILES

fetch https://downloads.volatilityfoundation.org/volatility3/symbols/windows.zip "$EVD/symbols/windows.zip"
check "$EVD/symbols/windows.zip" 231d69735b9a5482b16bdbf1ec356e0a95574c44079e68dfb02ebddb34d55f3e
echo "ok   symbols/windows.zip"

# The desktop kernel's PDB (GUID and age from the image's CodeView record, as
# volatility3 asks for it) and its symbol table.
GUID=81BC5C377C525081645F9958F209C527
AGE=1
pdb="$RAW/ntkrnlmp.pdb"
fetch "https://msdl.microsoft.com/download/symbols/ntkrnlmp.pdb/$GUID$AGE/ntkrnlmp.pdb" "$pdb"
check "$pdb" bc88e1752c1a3d4c0db1cf25b014c587277d5fb1951587c0c07c49551d49504c
isf="$EVD/symbols/windows/ntkrnlmp.pdb/$GUID-$AGE.json.xz"
if [ ! -s "$isf" ]; then
    py=$(head -1 "$(command -v vol)" | cut -c3-)
    (cd "$RAW" && "$py" -m volatility3.framework.symbols.windows.pdbconv -f ntkrnlmp.pdb -g "$GUID$AGE" -o isf.json.xz >/dev/null 2>&1)
    mv "$RAW/isf.json.xz" "$isf"
fi
echo "ok   symbols/windows/ntkrnlmp.pdb/$GUID-$AGE.json.xz"

# Both images must now be readable with no network.
for img in citadeldc01.mem DESKTOP-SDN1RPT.mem; do
    info=$(vol --offline -q -s "$EVD/symbols" -f "$EVD/$img" windows.info 2>&1 || true)
    case "$info" in
    *NtMajorVersion*) ;;
    *) echo "volatility3 cannot read $img offline with $EVD/symbols:" >&2; echo "$info" | tail -5 >&2; exit 1 ;;
    esac
    echo "ok   $img reads offline"
done
rm -f "$EVD/.preparing"
