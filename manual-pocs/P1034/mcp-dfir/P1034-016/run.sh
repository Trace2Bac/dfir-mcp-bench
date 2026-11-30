#!/bin/sh
# Runs this PoC with the bench runner on Windows (Git Bash, not elevated),
# outside Docker, the way ./bench.sh poc runs it inside the image. The runner
# is called through run_poc directly (python -m bench needs httpx, which the
# runner venv does not have; the PoC path does not use it). The runner's
# temporary folders go under D:/dfir-exec/manual-poc/_tmp.
cd "$(dirname "$0")/../../../.." || exit 1
P=manual-pocs/P1034/mcp-dfir/P1034-016
rm -rf "$P/runs/305fcad"
mkdir -p D:/dfir-exec/manual-poc/_tmp
TMP=D:/dfir-exec/manual-poc/_tmp TEMP=D:/dfir-exec/manual-poc/_tmp PYTHONPATH=runner BENCH_SERVER_CMD='C:/Users/dongg/.venvs/md313/Scripts/python.exe -I ${STUBS}/launch.py --case-dir ${DB_DIR}/P1034-016-case'   /c/Users/dongg/.venvs/benchrun/Scripts/python.exe -X utf8 -c 'import sys; from bench.poc import run_poc; r = run_poc(sys.argv[1], sys.argv[2], with_model=False); print(r["result"], r["reproduced_runs"]); [print(c["ok"], c.get("note_ko", "")) for c in r["checks"]]' "$P/poc.yaml" "$P/runs/305fcad"
docker rm -f P1034-016-case-forensics >/dev/null 2>&1; docker ps -a --filter name=P1034-016-case-forensics --format "{{.Names}}"
