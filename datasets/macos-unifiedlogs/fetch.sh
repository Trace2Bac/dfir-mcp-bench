#!/usr/bin/env bash
# macOS unified log archives from Mandiant's macos-UnifiedLogs test data
# (release v1.0.0, test_data.zip, about 670 MB). Only the macOS 10.13 High
# Sierra archive is unpacked (about 71 MB): the UnifiedLogReader that
# servers bundle reads that format.
# Run through `./bench.sh prepare macos-unifiedlogs`, which runs it in Docker:
#   data/raw/macos-unifiedlogs/test_data.zip
#   data/evidence/macos-unifiedlogs/system_logs_high_sierra.logarchive/
set -euo pipefail
cd "$(dirname "$0")/../.."

URL=https://github.com/mandiant/macos-UnifiedLogs/releases/download/v1.0.0/test_data.zip
SHA256=fdddef89da223be8e2d5b0b90c3364eb7dbfc55126db3cf37f36a619de1e4a2a
ARCHIVE=system_logs_high_sierra.logarchive

RAW=data/raw/macos-unifiedlogs
EVD=data/evidence/macos-unifiedlogs
mkdir -p "$RAW" "$EVD"
touch "$EVD/.preparing"

zip="$RAW/test_data.zip"
if [ ! -f "$zip" ]; then
    curl -fL --retry 3 -C - -o "$zip.part" "$URL"
    mv "$zip.part" "$zip"
fi
got=$(sha256sum "$zip" | cut -d' ' -f1)
if [ "$got" != "$SHA256" ]; then
    rm -f "$zip"
    echo "sha256 mismatch for $zip: $got (expected $SHA256); removed it, run prepare again" >&2; exit 1
fi
echo "ok   test_data.zip"

rm -rf "${EVD:?}/$ARCHIVE" "$EVD/tmp"
python3 - "$zip" "$EVD/tmp" "test_data/$ARCHIVE/" <<'EOF'
import sys, zipfile
src, out, prefix = sys.argv[1:]
with zipfile.ZipFile(src) as z:
    z.extractall(out, [n for n in z.namelist() if n.startswith(prefix)])
EOF
mv "$EVD/tmp/test_data/$ARCHIVE" "$EVD/$ARCHIVE"
rm -rf "$EVD/tmp"
echo "ok   $EVD/$ARCHIVE ($(find "$EVD/$ARCHIVE" -name '*.tracev3' | wc -l) tracev3 files)"
rm -f "$EVD/.preparing"
