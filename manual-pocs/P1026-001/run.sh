#!/bin/sh
# Runs the PoC beside this file the way ./bench.sh poc does, plus a read-only
# mount of the real image and --network none. Git Bash: MSYS_NO_PATHCONV=1.
X="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
IMG=dfir-mcp-bench/mulder:mulder-3164843
MEM="${MEM:?set MEM to the path of a Windows memory image}"
MSYS_NO_PATHCONV=1 docker run --rm --network none --entrypoint "" --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -e BENCH_IMAGE_ID="$(docker image inspect -f '{{.Id}}' "$IMG")" \
  -e BENCH_SERVER_CMD='mulder serve --db-dir ${DB_DIR}' \
  -v "$MEM:/realmem/mem/WKS-0412.mem:ro" \
  -v "$X:/pocs/P1026/mulder/P1026-001:ro" -v "$X/runs/3164843:/out" \
  "$IMG" python3 -m bench poc /pocs/P1026/mulder/P1026-001/poc.yaml --out /out --no-model
