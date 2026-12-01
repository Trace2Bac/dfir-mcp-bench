#!/bin/sh
# Runs this PoC with the bench runner on Windows (Git Bash, not elevated),
# outside Docker. The server runs from D:/dfir-exec/manual-poc/P1002-002/src
# (git archive of CIIT 39e8509) so all its output stays in the test folder.
cd "$(dirname "$0")/../../../.." || exit 1
P=manual-pocs/P1002/cyber-incident-triage/P1002-002
rm -rf "$P/runs/39e8509"
mkdir -p D:/dfir-exec/manual-poc/_tmp
TMP=D:/dfir-exec/manual-poc/_tmp TEMP=D:/dfir-exec/manual-poc/_tmp PYTHONPATH=runner BENCH_SERVER_CMD="sh -c 'export PYTHONUTF8=1 && cd D:/dfir-exec/manual-poc/P1002-002/src && exec C:/Users/dongg/.venvs/cyb313/Scripts/python.exe main.py'" /c/Users/dongg/.venvs/benchrun/Scripts/python.exe -X utf8 -c 'import sys; from bench.poc import run_poc; r = run_poc(sys.argv[1], sys.argv[2], with_model=False); print(r["result"], r["reproduced_runs"]); [print(c["ok"], c.get("note_ko", "")) for c in r["checks"]]' "$P/poc.yaml" "$P/runs/39e8509"
