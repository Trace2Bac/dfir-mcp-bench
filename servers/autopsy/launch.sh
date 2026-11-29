#!/bin/sh
# Starts Autopsy's MCP server the way the bench runs it, on MCP stdio:
#
#   1. the Java side (McpServer, McpProtocolHandler and TskQueryService from
#      the analysed commit, started by BenchLauncher in place of Autopsy's
#      @OnStart module) on 127.0.0.1:8743, with the case database open;
#   2. then, in the foreground on this process's stdin/stdout, the STDIO
#      wrapper Autopsy ships (Tools/autopsy-mcp-stdio/autopsy-mcp-stdio.js),
#      which proxies tools/list and tools/call to it.
#
# Usage: launch.sh DB_DIR EVIDENCE
#
# LOCALAPPDATA (where both sides keep mcp-config.properties, mcp-token and
# mcp-stdio.log) is DB_DIR/localappdata unless set. The case database is
# AUTOPSY_CASE_DB, EVIDENCE/autopsy.db unless set; if that file does not
# exist, the server runs with no case open. It is opened in place and
# read-write, as Autopsy opens a case's autopsy.db. AUTOPSY_CASE_NAME is the
# case's display name (the database's folder name unless set). The Java
# side's log is DB_DIR/autopsy-mcp.log.
set -eu
db_dir=$1
evidence=$2
export LOCALAPPDATA="${LOCALAPPDATA:-$db_dir/localappdata}"
case_db="${AUTOPSY_CASE_DB-$evidence/autopsy.db}"
[ -f "$case_db" ] || case_db=
mcp_dir="$LOCALAPPDATA/autopsy/mcp"
mkdir -p "$mcp_dir"
rm -f "$mcp_dir/bench-ready" "$mcp_dir/mcp-token"

java -Djava.library.path=/usr/local/lib -Djava.awt.headless=true \
    -cp '/opt/autopsy-bench/classes:/opt/autopsy-bench/lib/*' \
    org.sleuthkit.autopsy.mcp.BenchLauncher "$case_db" "${AUTOPSY_CASE_NAME:-}" \
    >>"$db_dir/autopsy-mcp.log" 2>&1 </dev/null &
java_pid=$!
trap 'kill "$java_pid" 2>/dev/null || true' EXIT INT TERM

# Wait up to 120 s for the Java side (it writes bench-ready once the case is
# loaded and the token file is written).
i=0
while [ ! -f "$mcp_dir/bench-ready" ]; do
    if ! kill -0 "$java_pid" 2>/dev/null; then
        echo "autopsy MCP server exited; see $db_dir/autopsy-mcp.log" >&2
        exit 1
    fi
    i=$((i + 1))
    [ "$i" -le 1200 ] || { echo "autopsy MCP server did not start" >&2; exit 1; }
    sleep 0.1
done

/opt/node/bin/node /opt/autopsy/Tools/autopsy-mcp-stdio/autopsy-mcp-stdio.js
