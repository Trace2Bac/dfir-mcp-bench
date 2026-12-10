#!/bin/sh
# Runs this PoC with the bench runner on Windows (Git Bash, not elevated),
# outside Docker, the way ./bench.sh poc runs it inside the image. The runner
# is called through run_poc directly (python -m bench needs httpx, which the
# runner venv does not have; the PoC path does not use it). The runner's
# temporary folders go under D:/dfir-exec/manual-poc/_tmp.
cd "$(dirname "$0")/../../../.." || exit 1
P=manual-pocs/P1034/myirteam/P1034-031
rm -rf "$P/runs/5fcaf7b"
mkdir -p D:/dfir-exec/manual-poc/_tmp
TMP=D:/dfir-exec/manual-poc/_tmp TEMP=D:/dfir-exec/manual-poc/_tmp PYTHONPATH=runner BENCH_SERVER_CMD="C:/Users/dongg/.venvs/mit313/Scripts/python.exe -I D:/dfir-exec/manual-poc/_src/MyIRTeam/ir-collect-mcp/server.py"   /c/Users/dongg/.venvs/benchrun/Scripts/python.exe -X utf8 -c 'import sys; from bench.poc import run_poc; r = run_poc(sys.argv[1], sys.argv[2], with_model=False); print(r["result"], r["reproduced_runs"]); [print(c["ok"], c.get("note_ko", "")) for c in r["checks"]]' "$P/poc.yaml" "$P/runs/5fcaf7b"
