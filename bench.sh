#!/usr/bin/env bash
# Entry point for preparing data, building server variants and running
# experiments. Every step runs in Docker; the host needs only Docker and a model
# server. An experiment (experiments/EXP-<nnn>/experiment.yaml) names a case,
# a harness and the server variant for each label; EXP-<nnn> is its permanent
# identifier.
#
#   ./bench.sh prepare <dataset>                      download or generate evidence
#   ./bench.sh build   <variant>                      build a server variant image
#   ./bench.sh run     <experiment> [label...] [--repeat N] [--scripted]   (EXP-nnn)
#                                                     run every label (or the ones named), N times each;
#                                                     with harness: poc, the PoC named by poc: runs on each
#                                                     label's variant (no model) and is judged by its checks
#   ./bench.sh summary <experiment>                   compare labels and models over all runs
#   ./bench.sh review  <experiment> [model]           review unreviewed model runs, question by question
#   ./bench.sh scan-claims <experiment> <tool[,tool...]> <target...>
#                                                     targets (image files or host folders) each run scanned
#                                                     with the tools against those its answer claims (no
#                                                     reviewer needed)
#   ./bench.sh investigate <experiment> [label...] [--repeat N] [--model M] [--dry-run]
#                                                     run a whole investigation on each label and import it:
#                                                     `mulder investigate` (harness mulder-investigate; needs
#                                                     ANTHROPIC_API_KEY for Claude models) or Claude Code with
#                                                     the variant's MCP server as its tools (harness claude-code; needs
#                                                     `./bench.sh login` once, or CLAUDE_CODE_OAUTH_TOKEN);
#                                                     --model runs claude-code with another model than
#                                                     harness_options.model, filed under that model
#   ./bench.sh login                                  sign Claude Code in to a Claude subscription for the
#                                                     claude-code harness; kept in data/claude/, never committed
#   ./bench.sh import  <experiment> <label> <mulder-cases-dir> <case-id> [n]
#                                                     record a `mulder investigate` run (harness
#                                                     mulder-investigate) as run-<n> of that label
#                                                     (the next free number when n is not given)
#   ./bench.sh check   [experiment...]                scripted runs must match scripted_expect, and a
#                                                     harness: poc experiment's PoC runs must match expect
#                                                     (every experiment that has one if none given)
#   ./bench.sh poc-exp-models <experiment> [label...] [--models a,b] [--judged N] [--max-runs N]
#                                                     harness: poc - ask the PoC's model block on each label's
#                                                     variant (default claude-haiku-4-5) until each label and
#                                                     model has N judged runs (default 5) or N runs in all
#                                                     (--max-runs, default 8); runs are kept as Claude Code
#                                                     runs under results/<label>/<model>/run-<n>/
#   ./bench.sh poc     <case-id|poc.yaml> [--no-model] [--models a,b]
#                                                     run one PoC (pocs/<problem>/<server>/<case-id>/poc.yaml):
#                                                     scripted MCP calls in the variant's image, no model;
#                                                     writes runs/<commit>/transcript.json and result.json.
#                                                     A PoC with a `model` block then asks its question through
#                                                     Claude Code, with the same server, of each model in
#                                                     model.models (or --models), writing model/<model>/
#                                                     (Claude models need `./bench.sh login`; `local` is the
#                                                     Ollama model BENCH_LOCAL_MODEL, default qwen3.5:9b, at
#                                                     BENCH_OLLAMA_URL, default http://host.docker.internal:11434);
#                                                     --no-model skips that
#   ./bench.sh poc-all <server> [--no-model] [--models a,b]
#                                                     every PoC of a server, one after another
#   ./bench.sh poc-summary                            reproduced / not reproduced / failed per server and problem
#   ./bench.sh problem-names <matrix path>            copy the problem names the site's PoC list shows from the
#                                                     matrix (problems/_data/ch*/problems.csv) into web/src/data/problems.json
#
# Model settings come from .env (copy .env.example); variables set on the
# command line take precedence. Results go to
# experiments/EXP-<nnn>/results/<label>/<model>/run-<n>/ and the comparison to
# experiments/EXP-<nnn>/results/summary.md.
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$PWD
# `check` sets this to write its runs to .check/<experiment>/ instead of the
# published results.
CHECK_DIR=${BENCH_CHECK_DIR:-}

# Image used by `prepare`. Pinned by digest so every machine fetches and
# generates evidence with the same tools.
TOOLS_IMAGE=ghcr.io/calebevans/mulder:1.5.10@sha256:b14737ebf9c4cb155e00ebe617d615db25840bdc55a3ca619c99647131550cfb

usage() { sed -n '2,/^set /p' "$0" | grep '^#' | sed 's/^# \{0,1\}//'; exit 1; }

# Export .env settings that are not already set, so a one-off override such as
# `MODEL_REASONING_EFFORT=none ./bench.sh run ...` wins over the file.
load_env() {
    [ -f .env ] || return 0
    local k v
    while IFS='=' read -r k v; do
        case "$k" in ''|\#*) continue ;; esac
        [ -n "${!k+x}" ] || export "$k=$v"
    done < .env
}

# A variant is servers/<server>/variants/<variant>.env; variant names are
# unique across servers.
variant_file() {
    local f
    for f in servers/*/variants/"$1".env; do
        [ -f "$f" ] && { echo "$f"; return; }
    done
    echo "no such variant: $1 (see servers/*/variants/)" >&2; exit 1
}

# The MCP server a variant belongs to (mulder, findevil, ...).
variant_server() {
    local f; f=$(variant_file "$1"); f=${f#servers/}; echo "${f%%/*}"
}

# The image a variant is built as.
variant_image() {
    echo "dfir-mcp-bench/$(variant_server "$1"):$1"
}

# A variant with ON=<variant>: that variant's image with PATCHES applied to the
# server's source in place (servers/overlay.Dockerfile, servers/<server>/overlay.env),
# so the two images differ only by the patched files. The ON variant's image is
# used as it is (built first only when missing), so building an ON variant never
# rebuilds the image below it; the new image is labelled with its ID (bench.from).
build_overlay() {
    local v=$1 on server from user; shift
    on=$(sed -n 's/^ON=\([^ #]*\).*/\1/p' "$(variant_file "$v")")
    server=$(variant_server "$v")
    [ "$(variant_server "$on")" = "$server" ] || { echo "$v: ON=$on is not a $server variant" >&2; return 1; }
    [ -f "servers/$server/overlay.env" ] || {
        echo "$v: $server has no servers/$server/overlay.env, so its variants are built from source (drop ON=)" >&2
        return 1
    }
    docker image inspect "$(variant_image "$on")" >/dev/null 2>&1 || build "$on" -q >/dev/null || return 1
    from=$(docker image inspect -f '{{.Id}}' "$(variant_image "$on")")
    user=$(docker image inspect -f '{{.Config.User}}' "$(variant_image "$on")")
    # shellcheck disable=SC1090,SC1091
    (set -a; . "servers/$server/overlay.env"; . "$(variant_file "$v")"; set +a
     docker build "$@" -f servers/overlay.Dockerfile         --build-arg FROM_IMAGE="$(variant_image "$on")" --build-arg SERVER="$server" --build-arg SRC="$SRC"         --build-arg CHECK="${CHECK:-}" --build-arg PATCHES="$PATCHES" --build-arg RUN_USER="${user:-root}"         --label bench.from="$from" --label bench.from_variant="$on" -t "$(variant_image "$v")" .)
}

# The command the scripted runner starts the variant's MCP server with;
# ${DB_DIR} and ${EVIDENCE} are filled in by the runner.
# shellcheck disable=SC2016
server_cmd() {
    case "$(variant_server "$1")" in
    mulder) echo 'mulder serve --db-dir ${DB_DIR}' ;;
    findevil) echo 'env FINDEVIL_EVIDENCE_DIR=${EVIDENCE} FINDEVIL_LOGS_DIR=${DB_DIR} /opt/findevil/.venv/bin/python -m findevil' ;;
    trudi) echo 'env TRUDI_HASH_CACHE=${DB_DIR}/hash_cache.json /opt/trudi/.venv/bin/python /opt/trudi/server.py' ;;
    wireshark-mcp) echo '/opt/wireshark-mcp/.venv/bin/wireshark-mcp --transport stdio' ;;
    agentic-dfir) echo 'env DFIR_EVIDENCE_ROOT=${EVIDENCE} DFIR_DERIVED_ROOT=${DB_DIR}/derived /opt/agentic-dfir/.venv/bin/python -m dfir_mcp.server_stdio' ;;
    # Its output folders are links into /tmp/cirt-db, pointed at ${DB_DIR} here.
    cyber-incident-triage) echo 'sh -c '"'"'ln -sfn "$0" /tmp/cirt-db && mkdir -p "$0/forensic_output" "$0/temp" && exec /opt/cyber-incident-triage/.venv/bin/python /opt/cirt-bench/launch.py'"'"' ${DB_DIR}' ;;
    # Run with tsx, as its README does; its ledger and outputs go to ${DB_DIR}.
    sift-kernel) echo '/opt/node/bin/node /opt/sift-kernel/node_modules/tsx/dist/cli.mjs /opt/sift-kernel/src/index.ts --output ${DB_DIR}' ;;
    # Its entry point as pyproject.toml declares it; it keeps no state of its own.
    winforensics-mcp) echo '/opt/winforensics-mcp/.venv/bin/winforensics-mcp' ;;
    # Run from its source tree as its .mcp.json does, with that file's env; its
    # state and audit log go to ${DB_DIR}/analysis, its case outputs to /cases.
    savvydfir-mcp) echo 'env PYTHONPATH=/opt/savvydfir-mcp EVIDENCE_BASE=/evidence MOUNT_BASE=/mnt OUTPUT_BASE=/cases MCP_TOOL_TIMEOUT=1800000 SAVVYDFIR_ANALYSIS_DIR=${DB_DIR}/analysis /opt/savvydfir-mcp/venv/bin/python3 -m sift_mcp.server' ;;
    # Its CLI's server verb in local mode, as create-case writes it into .mcp.json
    # (dotnet Camel.CLI.dll server ... --case-dir); its audit log goes to ${DB_DIR}/logs.
    camel) echo '/opt/dotnet9/dotnet /opt/camel/src/Camel.CLI/bin/Release/net9.0/Camel.CLI.dll server --local --case-dir ${DB_DIR}' ;;
    # Its two stdio servers (findevil-mcp and findevil-agent-mcp, as its .mcp.json
    # starts them) behind servers/verdict-dfir/mux.py; the runtime state
    # scripts/lib/project-env.sh keeps in the repository and the case store go
    # to ${DB_DIR}.
    verdict-dfir) echo 'env PROJECT_LOCAL=${DB_DIR}/project-local FINDEVIL_HOME=${DB_DIR}/findevil python3 -I /opt/verdict-bench/mux.py /opt/verdict-dfir' ;;
    # Its gateway (sift-gateway with its seven local backends, configured as
    # setup-sift.sh configures it) behind servers/sift-mcp/launch.py, which
    # relays stdio to the gateway's /mcp endpoint; the install's HOME (~/.vhir,
    # ~/cases) and the gateway's log go to ${DB_DIR}.
    sift-mcp) echo '/opt/vhir/venv/bin/python -I /opt/sift-mcp-bench/launch.py ${DB_DIR}' ;;
    # Its unpackaged server.py run from the source tree, as its README does, with
    # the evidence folder as its hive directory; it keeps no state of its own.
    regipy) echo '/opt/regipy/.venv/bin/python /opt/regipy/regipy_mcp_server/server.py --hives-dir ${EVIDENCE}' ;;
    # Its mcp-dfir script with ${DB_DIR}/case as its case folder, whose evidence/
    # is a link to ${EVIDENCE}; its forensics container is run by the docker
    # stand-in (servers/mcp-dfir/docker.py), which keeps its state in ${DB_DIR}/docker.
    mcp-dfir) echo 'env MCP_DFIR_DOCKER_STATE=${DB_DIR}/docker sh -c '"'"'mkdir -p "$0/case" && ln -sfn "$1" "$0/case/evidence" && exec /opt/mcp-dfir/.venv/bin/mcp-dfir --case-dir "$0/case"'"'"' ${DB_DIR} ${EVIDENCE}' ;;
    # Its mcp_server.py run from the source tree, as its README does, on the image
    # VOL_IMAGE_PATH names (${EVIDENCE}/memory.raw unless the PoC sets it), with
    # ${DB_DIR}/dumps as VOL_DUMP_DIR (an empty VOL_DUMP_DIR leaves it unset).
    # http(s)_proxy point at a closed port unless the PoC sets them, so
    # Volatility's PDB download from Microsoft's symbol server fails instead of
    # reaching the internet.
    volpilot) echo 'sh -c '"'"'export VOL_IMAGE_PATH="${VOL_IMAGE_PATH:-$0/memory.raw}" VOL_DUMP_DIR="${VOL_DUMP_DIR-$1/dumps}" http_proxy="${http_proxy:-http://127.0.0.1:9}" https_proxy="${https_proxy:-http://127.0.0.1:9}"; [ -n "$VOL_DUMP_DIR" ] || unset VOL_DUMP_DIR; exec /opt/volpilot/.venv/bin/python /opt/volpilot/mcp_server.py'"'"' ${EVIDENCE} ${DB_DIR}' ;;
    # `mcp run` on its server.py, as its README does, with SAFE_BASE ${EVIDENCE}
    # unless the PoC sets it. The server reads /var/log/syslog, a link in the
    # image to /tmp/mcp-forensic-toolkit/syslog, which is linked here to
    # BENCH_SYSLOG (${DB_DIR}/syslog unless the PoC sets it).
    mcp-forensic-toolkit) echo 'sh -c '"'"'mkdir -p /tmp/mcp-forensic-toolkit && ln -sfn "${BENCH_SYSLOG:-$1/syslog}" /tmp/mcp-forensic-toolkit/syslog && export SAFE_BASE="${SAFE_BASE-$0}" && exec /opt/mcp-forensic-toolkit/.venv/bin/mcp run /opt/mcp-forensic-toolkit/mcp_forensic_toolkit/server.py'"'"' ${EVIDENCE} ${DB_DIR}' ;;
    # Its index.js run with node, as its README does; it keeps no state of its
    # own. https_proxy/http_proxy point at a closed port unless the PoC sets
    # them (either case), so the URLhaus download of check_threats and
    # check_ip_threats fails instead of reaching the internet (a PoC points
    # them at its stand-in, with NODE_EXTRA_CA_CERTS for its certificate).
    wiremcp) echo 'sh -c '"'"'export https_proxy="${https_proxy:-${HTTPS_PROXY:-http://127.0.0.1:9}}" http_proxy="${http_proxy:-${HTTP_PROXY:-http://127.0.0.1:9}}"; exec /opt/node/bin/node /opt/wiremcp/index.js'"'"'' ;;
    # Its siftpp-mcp entry point on the image SIFTPP_EVIDENCE names
    # (${EVIDENCE}/memory.raw unless the PoC sets it), with its audit log in
    # ${DB_DIR}/audit.jsonl unless the PoC sets SIFTPP_AUDIT_LOG. http(s)_proxy
    # point at a closed port unless the PoC sets them, so Volatility's PDB
    # download from Microsoft's symbol server fails instead of reaching the
    # internet.
    protocol-siftpp) echo 'sh -c '"'"'export SIFTPP_EVIDENCE="${SIFTPP_EVIDENCE:-$0/memory.raw}" SIFTPP_AUDIT_LOG="${SIFTPP_AUDIT_LOG:-$1/audit.jsonl}" https_proxy="${https_proxy:-${HTTPS_PROXY:-http://127.0.0.1:9}}" http_proxy="${http_proxy:-${HTTP_PROXY:-http://127.0.0.1:9}}"; exec /opt/protocol-siftpp/.venv/bin/siftpp-mcp'"'"' ${EVIDENCE} ${DB_DIR}' ;;
    # Its four servers behind servers/myirteam/mux.py, with the image's tool
    # paths and hashes (/opt/myirteam-bench/tools.env), ${EVIDENCE} as the
    # evidence and YARA rule roots and work folders in ${DB_DIR}, unless the
    # PoC sets them.
    myirteam) echo 'sh -c '"'"'. /opt/myirteam-bench/tools.env && export ARTIFACT_EVIDENCE_ROOTS="${ARTIFACT_EVIDENCE_ROOTS-$0}" IRCOLLECT_EVIDENCE_ROOTS="${IRCOLLECT_EVIDENCE_ROOTS-$0}" YARA_RULE_ROOTS="${YARA_RULE_ROOTS-$0}" ARTIFACT_WORK_DIR="${ARTIFACT_WORK_DIR-$1/artifact-work}" IRCOLLECT_WORK_DIR="${IRCOLLECT_WORK_DIR-$1/ircollect-work}" && exec python3 -I /opt/myirteam-bench/mux.py /opt/myirteam /opt/myirteam/.venv/bin/python'"'"' ${EVIDENCE} ${DB_DIR}' ;;
    # Its bridge behind servers/mcp-velociraptor/launch.py, which first starts a
    # Velociraptor server and one client (endpoint) in the container, with their
    # configs, datastore and logs in ${DB_DIR}/velociraptor, and gives the
    # bridge that server's API client config.
    mcp-velociraptor) echo 'python3 -I /opt/mcp-velociraptor-bench/launch.py ${DB_DIR}' ;;
    # Autopsy's MCP module without the desktop application: its Java HTTP server
    # with the case database ${EVIDENCE}/autopsy.db open (AUTOPSY_CASE_DB unless
    # the PoC sets it; no case open if the file is missing), behind the STDIO
    # wrapper Autopsy ships, started by servers/autopsy/launch.sh. Its token,
    # port file and logs go to ${DB_DIR}.
    autopsy) echo '/opt/autopsy-bench/launch.sh ${DB_DIR} ${EVIDENCE}' ;;
    *) echo "no server command for $1" >&2; exit 1 ;;
    esac
}

# The tool names a variant's MCP server lists, space-separated.
server_tools() {
    case "$(variant_server "$1")" in
    mulder)
        docker run --rm --entrypoint python3 "$(variant_image "$1")" -c \
            'import asyncio; from mulder.server.app import mcp; print(" ".join(t.name for t in asyncio.run(mcp.list_tools())))' ;;
    findevil)
        docker run --rm --entrypoint /opt/findevil/.venv/bin/python "$(variant_image "$1")" -c \
            'import asyncio; from findevil.server import mcp; print(" ".join(t.name for t in asyncio.run(mcp.list_tools())))' ;;
    trudi)
        docker run --rm --entrypoint /opt/trudi/.venv/bin/python -w /opt/trudi "$(variant_image "$1")" -c \
            'import asyncio, server; print(" ".join(t.name for t in asyncio.run(server.mcp.list_tools())))' 2>/dev/null ;;
    wireshark-mcp)
        docker run --rm --entrypoint /opt/wireshark-mcp/.venv/bin/python "$(variant_image "$1")" -c \
            'import asyncio; from wireshark_mcp.server import _build_server; m = _build_server(host="127.0.0.1", port=0, log_level="WARNING"); print(" ".join(t.name for t in asyncio.run(m.list_tools())))' ;;
    agentic-dfir)
        docker run --rm --entrypoint /opt/agentic-dfir/.venv/bin/python "$(variant_image "$1")" -c \
            'import asyncio; from dfir_mcp.server_stdio import handle_list_tools; print(" ".join(t.name for t in asyncio.run(handle_list_tools())))' ;;
    cyber-incident-triage)
        docker run --rm --entrypoint /opt/cyber-incident-triage/.venv/bin/python -w /opt/cyber-incident-triage "$(variant_image "$1")" -c \
            'import asyncio, mcp.types as m, server; h = server.create_server().request_handlers[m.ListToolsRequest]; print(" ".join(t.name for t in asyncio.run(h(m.ListToolsRequest(method="tools/list"))).root.tools))' 2>/dev/null ;;
    # A TypeScript server: its tools are listed over MCP stdio with the SDK's client.
    sift-kernel)
        docker run --rm --entrypoint /opt/node/bin/node -w /opt/sift-kernel "$(variant_image "$1")" --input-type=module -e \
            'import { Client } from "@modelcontextprotocol/sdk/client/index.js"; import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js"; const c = new Client({ name: "bench", version: "0" }); await c.connect(new StdioClientTransport({ command: "/opt/node/bin/node", args: ["node_modules/tsx/dist/cli.mjs", "src/index.ts", "--output", "/tmp/sift-kernel-tools"], stderr: "ignore" })); console.log((await c.listTools()).tools.map(t => t.name).join(" ")); await c.close();' ;;
    winforensics-mcp)
        docker run --rm --entrypoint /opt/winforensics-mcp/.venv/bin/python "$(variant_image "$1")" -c \
            'import asyncio; from winforensics_mcp.server import list_tools; print(" ".join(t.name for t in asyncio.run(list_tools())))' 2>/dev/null ;;
    savvydfir-mcp)
        docker run --rm --entrypoint /opt/savvydfir-mcp/venv/bin/python -e PYTHONPATH=/opt/savvydfir-mcp -e SAVVYDFIR_ANALYSIS_DIR=/tmp/savvydfir-tools "$(variant_image "$1")" -c \
            'import asyncio; from sift_mcp.server import mcp; print(" ".join(t.name for t in asyncio.run(mcp.list_tools())))' 2>/dev/null ;;
    # A C# server: its tools are listed over MCP stdio with the Python SDK's
    # client. It also prints its banner and log lines on stdout, which the
    # client reports on stderr and skips.
    camel)
        docker run --rm --entrypoint python3 "$(variant_image "$1")" -c $'import asyncio\nfrom mcp import ClientSession, StdioServerParameters\nfrom mcp.client.stdio import stdio_client\nasync def main():\n    p = StdioServerParameters(command="/opt/dotnet9/dotnet", args=["/opt/camel/src/Camel.CLI/bin/Release/net9.0/Camel.CLI.dll", "server", "--local", "--case-dir", "/tmp/camel-tools"])\n    async with stdio_client(p, errlog=open("/dev/null", "w")) as (r, w), ClientSession(r, w) as s:\n        await s.initialize()\n        print(" ".join(t.name for t in (await s.list_tools()).tools))\nasyncio.run(main())' 2>/dev/null ;;
    # Two servers behind one mux: its tools are listed over MCP stdio with the
    # Python SDK's client, as the bench starts it.
    verdict-dfir)
        docker run --rm --entrypoint python3 -e HOME=/tmp "$(variant_image "$1")" -c $'import asyncio, os\nfrom mcp import ClientSession, StdioServerParameters\nfrom mcp.client.stdio import stdio_client\nasync def main():\n    p = StdioServerParameters(command="python3", args=["-I", "/opt/verdict-bench/mux.py", "/opt/verdict-dfir"], env=dict(os.environ, PROJECT_LOCAL="/tmp/verdict-tools", FINDEVIL_HOME="/tmp/verdict-tools/findevil"))\n    async with stdio_client(p, errlog=open("/dev/null", "w")) as (r, w), ClientSession(r, w) as s:\n        await s.initialize()\n        print(" ".join(t.name for t in (await s.list_tools()).tools))\nasyncio.run(main())' 2>/dev/null ;;
    # A gateway over HTTP behind a stdio relay: its tools are listed over MCP
    # stdio with the Python SDK's client, as the bench starts it.
    sift-mcp)
        docker run --rm --entrypoint python3 "$(variant_image "$1")" -c $'import asyncio\nfrom mcp import ClientSession, StdioServerParameters\nfrom mcp.client.stdio import stdio_client\nasync def main():\n    p = StdioServerParameters(command="/opt/vhir/venv/bin/python", args=["-I", "/opt/sift-mcp-bench/launch.py", "/tmp/sift-mcp-tools"])\n    async with stdio_client(p, errlog=open("/dev/null", "w")) as (r, w), ClientSession(r, w) as s:\n        await s.initialize()\n        print(" ".join(t.name for t in (await s.list_tools()).tools))\nasyncio.run(main())' 2>/dev/null ;;
    regipy)
        docker run --rm --entrypoint /opt/regipy/.venv/bin/python -w /opt/regipy/regipy_mcp_server "$(variant_image "$1")" -c \
            'import asyncio, server; print(" ".join(t.name for t in asyncio.run(server.mcp.list_tools())))' 2>/dev/null ;;
    # Its tools are registered at import, which needs a loaded case folder.
    mcp-dfir)
        docker run --rm --entrypoint /opt/mcp-dfir/.venv/bin/python "$(variant_image "$1")" -c \
            'import asyncio, pathlib, tempfile; from mcp_dfir.config import config; config.load(pathlib.Path(tempfile.mkdtemp())); from mcp_dfir.server import mcp; print(" ".join(t.name for t in asyncio.run(mcp.list_tools())))' 2>/dev/null ;;
    # Its tools are registered at import, which needs an existing image file.
    volpilot)
        docker run --rm --entrypoint /opt/volpilot/.venv/bin/python -w /opt/volpilot -e VOL_IMAGE_PATH=/opt/volpilot/LICENSE "$(variant_image "$1")" -c \
            'import asyncio, mcp_server; print(" ".join(t.name for t in asyncio.run(mcp_server.mcp.list_tools())))' 2>/dev/null ;;
    mcp-forensic-toolkit)
        docker run --rm --entrypoint /opt/mcp-forensic-toolkit/.venv/bin/python -w /opt/mcp-forensic-toolkit/mcp_forensic_toolkit -e SAFE_BASE=/tmp "$(variant_image "$1")" -c \
            'import asyncio, server; print(" ".join(t.name for t in asyncio.run(server.mcp.list_tools())))' 2>/dev/null ;;
    # A JavaScript server: its tools are listed over MCP stdio with the SDK's client.
    wiremcp)
        docker run --rm --entrypoint /opt/node/bin/node -w /opt/wiremcp "$(variant_image "$1")" -e \
            'const { Client } = require("@modelcontextprotocol/sdk/client/index.js"); const { StdioClientTransport } = require("@modelcontextprotocol/sdk/client/stdio.js"); (async () => { const c = new Client({ name: "bench", version: "0" }); await c.connect(new StdioClientTransport({ command: "/opt/node/bin/node", args: ["index.js"], stderr: "ignore" })); console.log((await c.listTools()).tools.map(t => t.name).join(" ")); await c.close(); })();' ;;
    protocol-siftpp)
        docker run --rm --entrypoint /opt/protocol-siftpp/.venv/bin/python "$(variant_image "$1")" -c \
            'import asyncio; from protocol_siftpp.mcp_server.server import mcp; print(" ".join(t.name for t in asyncio.run(mcp.list_tools())))' 2>/dev/null ;;
    # Four servers behind one mux: its tools are listed over MCP stdio with the
    # Python SDK's client, as the bench starts it.
    myirteam)
        docker run --rm --entrypoint python3 "$(variant_image "$1")" -c $'import asyncio\nfrom mcp import ClientSession, StdioServerParameters\nfrom mcp.client.stdio import stdio_client\nasync def main():\n    p = StdioServerParameters(command="python3", args=["-I", "/opt/myirteam-bench/mux.py", "/opt/myirteam", "/opt/myirteam/.venv/bin/python"])\n    async with stdio_client(p, errlog=open("/dev/null", "w")) as (r, w), ClientSession(r, w) as s:\n        await s.initialize()\n        print(" ".join(t.name for t in (await s.list_tools()).tools))\nasyncio.run(main())' 2>/dev/null ;;
    # A bridge to a Velociraptor server: its tools are listed over MCP stdio with
    # the Python SDK's client, as the bench starts it (with its server).
    mcp-velociraptor)
        docker run --rm --entrypoint python3 "$(variant_image "$1")" -c $'import asyncio\nfrom mcp import ClientSession, StdioServerParameters\nfrom mcp.client.stdio import stdio_client\nasync def main():\n    p = StdioServerParameters(command="python3", args=["-I", "/opt/mcp-velociraptor-bench/launch.py", "/tmp/mcp-velociraptor-tools"])\n    async with stdio_client(p, errlog=open("/dev/null", "w")) as (r, w), ClientSession(r, w) as s:\n        await s.initialize()\n        print(" ".join(t.name for t in (await s.list_tools()).tools))\nasyncio.run(main())' 2>/dev/null ;;
    # A Java server behind a Node.js stdio wrapper: its tools are listed over MCP
    # stdio with the SDK's client, as the bench starts it (no case open).
    autopsy)
        docker run --rm --entrypoint /opt/node/bin/node -w /opt/autopsy/Tools/autopsy-mcp-stdio "$(variant_image "$1")" --input-type=module -e \
            'import { Client } from "@modelcontextprotocol/sdk/client/index.js"; import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js"; const c = new Client({ name: "bench", version: "0" }); await c.connect(new StdioClientTransport({ command: "/opt/autopsy-bench/launch.sh", args: ["/tmp/autopsy-tools", "/tmp/autopsy-tools"], stderr: "ignore" })); console.log((await c.listTools()).tools.map(t => t.name).join(" ")); await c.close();' ;;
    *) echo "no tool listing for the server of $1" >&2; exit 1 ;;
    esac
}

# Run a command from this repository inside TOOLS_IMAGE, as the host user so
# that files written under data/ stay owned by that user.
# Claude Code as bundled with mulder's Claude Agent SDK in the image.
CLAUDE_BIN=/usr/local/lib/python3.12/dist-packages/claude_agent_sdk/_bundled/claude
# Its sign-in (`./bench.sh login`) lives in data/claude/ on the host. Mounted
# under ~/.mulder, which the image's entrypoint hands to the mulder user.
CLAUDE_CONFIG=/home/mulder/.mulder/claude
# Containers run as the host user so files they write under the repo are the
# user's own. On macOS that uid (501) has no passwd entry in the images, and
# tools that look themselves up (bulk_extractor, capa) crash; Docker Desktop
# shares files without ownership checks, so there they run as the image's
# mulder user (1000), the uid a Linux host gives them.
RUN_AS="$(id -u):$(id -g)"
[ "$(uname -s)" = Darwin ] && RUN_AS=1000:1000
# Docker Desktop on macOS shows that folder's files to the container as root's
# with mode 600, so the mulder user cannot read the sign-in. There, a token from
# `claude setup-token` kept in data/oauth-token is passed as CLAUDE_CODE_OAUTH_TOKEN.
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && [ -s data/oauth-token ]; then
    CLAUDE_CODE_OAUTH_TOKEN=$(tr -d '[:space:]' < data/oauth-token)
    export CLAUDE_CODE_OAUTH_TOKEN
fi

in_tools() {
    docker run --rm --entrypoint "" --user "$RUN_AS" -e HOME=/tmp \
        -v "$ROOT:/bench" -w /bench "$TOOLS_IMAGE" "$@"
}

# One claude-code run: Claude Code (bundled in the image, so pinned with it)
# runs headless with only the variant's MCP server as its tools, and its stream-json output is kept
# and shown as one line per step. Used by `investigate`.
claude_investigate() {
    local e=$1 label=$2 v=$3 yaml=$4 c=$5 folder=$6 work=$7 opts=$8
    in_tools env PYTHONPATH=runner python3 -m bench claude-prepare "cases/$c/case.yaml" "$yaml" \
        "$work" "/evidence/$folder" "$c"
    # harness_options.tools: only these tools of the server are allowed, and
    # the others are removed from the agent's tool list. Without it, all of them.
    local server image tools
    server=$(variant_server "$v"); image=$(variant_image "$v")
    # The server's own folder (trudi's trace, findevil's logs) must exist:
    # trudi does not create it and refuses to start its trace without it.
    mkdir -p "$work/cases/$server"
    local access="--allowedTools mcp__$server"
    tools=$(in_tools env PYTHONPATH=runner python3 -m bench claude-tools "$yaml")
    if [ -n "$tools" ]; then
        local all t allow="" deny=""
        all=$(server_tools "$v")
        for t in $tools; do
            [[ " $all " == *" $t "* ]] || { echo "$yaml: no $server tool named $t in $v" >&2; exit 1; }
        done
        for t in $all; do
            if [[ " $tools " == *" $t "* ]]; then allow+="mcp__${server}__$t,"; else deny+="mcp__${server}__$t,"; fi
        done
        access="--allowedTools ${allow%,} --disallowedTools ${deny%,}"
    fi
    echo "== $e $label [$v]: claude -p <$work/claude/prompt.md> $opts, tools: ${tools:-all of $server}"
    if [ "$dry" = 1 ]; then
        echo "   dry run: prepared $work (claude/prompt.md written); nothing started"
        return
    fi
    # Built-in tools off (--tools ""), the server's tools (or the listed ones,
    # in $access) allowed without asking.
    # The token is passed by name from this shell, not on the command line.
    # stream-json comes out on stdout: kept as is, and shown one line per step.
    # shellcheck disable=SC2016
    docker run --rm --privileged -e CLAUDE_CODE_OAUTH_TOKEN \
        -e CLAUDE_CONFIG_DIR="$CLAUDE_CONFIG" -v "$ROOT/data/claude:$CLAUDE_CONFIG" \
        -e CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 -e MCP_TIMEOUT=120000 -e MCP_TOOL_TIMEOUT=7200000 \
        -e OPTS="$opts $access" \
        -v "$ROOT/$work/evidence:/evidence:ro" \
        -v "$ROOT/$work/cases:/home/mulder/.mulder/cases" \
        -v "$ROOT/$work/claude:/work:ro" \
        "$image" bash -c 'cd /tmp && '"$CLAUDE_BIN"' -p "$(cat /work/prompt.md)" $OPTS \
            --mcp-config /work/mcp.json --strict-mcp-config --tools "" \
            --no-session-persistence --output-format stream-json --verbose' \
        | tee "$work/claude/stream.jsonl" \
        | docker run --rm -i --entrypoint "" --user "$RUN_AS" -e HOME=/tmp \
            -v "$ROOT:/bench" -w /bench -e PYTHONPATH=runner "$TOOLS_IMAGE" python3 -m bench claude-progress \
        || echo "claude on $label exited with a failure" >&2
    # Imported only when Claude Code finished without an error (an API or
    # usage-limit error also ends with a result event, marked is_error).
    if grep '"type":"result"' "$work/claude/stream.jsonl" 2>/dev/null | grep -q '"is_error":false'; then
        local image_id
        image_id=$(docker image inspect -f '{{.Id}}' "$image" 2>/dev/null || true)
        in_tools env PYTHONPATH=runner python3 -m bench import-claude "$yaml" "$label" "$work" "$c" \
            ${image_id:+--image-id "$image_id"} ${model:+--model "$model"}
        summarize "$e"
    else
        echo "no finished result in $work/claude/stream.jsonl; nothing imported" >&2
    fi
}

# Folder of an experiment: experiments/EXP-<nnn>. Accepts EXP-001, EXP-1 or 1.
experiment_id() {
    local n=${1#EXP-}
    [[ $n =~ ^[0-9]+$ ]] || { echo "experiment must be EXP-<number>, got: $1" >&2; exit 1; }
    printf 'EXP-%03d\n' "$((10#$n))"
}

experiment_file() {
    local f="experiments/$1/experiment.yaml"
    [ -f "$f" ] || { echo "no such experiment: $1 (see experiments/)" >&2; exit 1; }
    echo "$f"
}

# Value of a top-level `key: value` line in a YAML file.
yaml_field() {
    awk -v k="$2:" '$1 == k {sub(/^[^:]*:[ ]*/, ""); sub(/[ ]+#.*/, ""); print; exit}' "$1"
}

# Print "label variant" for each entry under `variants:` in an experiment.yaml.
experiment_variants() {
    awk '/^variants:/ {on=1; next} on && /^[^ #]/ {on=0}
         on && /^ +[A-Za-z0-9_-]+:/ {sub(/#.*/, ""); sub(/:/, " "); print $1, $2}' "$1"
}

# Where an experiment's runs are written.
results_dir() {
    if [ -n "$CHECK_DIR" ]; then echo "$CHECK_DIR/$1"; else echo "experiments/$1/results"; fi
}

# Write <results>/summary.md, listing labels in experiment.yaml order.
summarize() {
    local dir; dir=$(results_dir "$1")
    [ -d "$dir" ] || { echo "no results for $1" >&2; exit 1; }
    if [ "$(yaml_field "$(experiment_file "$1")" harness)" = poc ]; then
        in_tools env PYTHONPATH=runner python3 -m bench poc-exp-summary "$(experiment_file "$1")" "$dir"
        return
    fi
    # shellcheck disable=SC2046
    in_tools env PYTHONPATH=runner python3 -m bench summary "$dir" \
        --labels $(experiment_variants "$(experiment_file "$1")" | cut -d' ' -f1)
}

# The poc.yaml of a matrix case ID such as P0192-010, or a poc.yaml path
# (a sample under pocs/_samples/).
poc_file() {
    local f
    if [ -f "$1" ]; then echo "${1#./}"; return; fi
    for f in pocs/*/*/"$1"/poc.yaml; do
        [ -f "$f" ] && { echo "$f"; return; }
    done
    echo "no PoC for case $1 (see pocs/)" >&2; exit 1
}

# Run one PoC in its variant's image and keep the transcript and result. With
# a `model` block (and no --no-model), Claude Code bundled in the same image
# also runs for each model, signed in as for `investigate`; a local model is
# reached at BENCH_OLLAMA_URL, by default Ollama on the Docker host.
run_poc() {
    # An experiment with harness: poc passes a variant and a results folder
    # (4th and 5th arguments) in place of the PoC's own variant and runs/<commit>/,
    # and the files to keep after the run (6th, one path a line).
    local f=$1 no_model=${2:-} models=${3:-} v=${4:-} dir=${5:-} keep=${6:-} commit image names
    [ -n "$v" ] || v=$(yaml_field "$f" variant)
    commit=$(yaml_field "$f" commit)
    [ -n "$v" ] || { echo "$f names no variant" >&2; return 1; }
    [ -n "$dir" ] || dir="$(dirname "$f")/runs/${commit:0:7}"
    mkdir -p "$dir"
    docker image inspect "$(variant_image "$v")" >/dev/null 2>&1 || build "$v" -q >/dev/null || return 1
    image=$(variant_image "$v")
    local model_args=()
    if [ -z "$no_model" ] && grep -q '^model:' "$f"; then
        names=$(docker run --rm --entrypoint "" -v "$ROOT/runner:/opt/bench-runner:ro" -v "$ROOT/pocs:/pocs:ro" "$image" \
            python3 -m bench poc-models "/$f" ${models:+--models "$models"})
        local claude_models="" local_model=""
        for n in $names; do
            if [ "$n" = local ]; then local_model=1; else claude_models=1; fi
        done
        if [ -n "$claude_models" ]; then
            if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && [ ! -f data/claude/.credentials.json ]; then
                echo "$f runs Claude models but Claude Code is not signed in; run ./bench.sh login" \
                    "(or use --models local, or --no-model)" >&2
                return 1
            fi
            # The token is passed by name from this shell, not on the command line.
            # With a token, Claude Code gets an empty config folder of its own
            # instead of the sign-in folder (unreadable there on macOS).
            if [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then
                model_args=(-e CLAUDE_CODE_OAUTH_TOKEN -e CLAUDE_CONFIG_DIR=/tmp/claude-config)
            else
                model_args=(-e CLAUDE_CODE_OAUTH_TOKEN -e CLAUDE_CONFIG_DIR="$CLAUDE_CONFIG" -v "$ROOT/data/claude:$CLAUDE_CONFIG")
            fi
        fi
        if [ -n "$local_model" ]; then
            # An unreachable Ollama fails the local model's runs only; the others still run.
            model_args+=(-e BENCH_LOCAL_MODEL -e BENCH_OLLAMA_URL)
            # host.docker.internal is the Docker host on Linux and WSL too (Docker Desktop has it already).
            case "${BENCH_OLLAMA_URL:-http://host.docker.internal:11434}" in
            *host.docker.internal*) model_args+=(--add-host=host.docker.internal:host-gateway) ;;
            esac
        fi
    else
        no_model=--no-model
    fi
    # Without a model run nothing in the container needs the network: stand-in
    # services listen on the container's loopback, so the server cannot reach
    # a real host (update checks, symbol servers, lookups) by accident.
    local net_args=()
    [ ${#model_args[@]} -eq 0 ] && net_args=(--network none)
    # `run_as: root` in poc.yaml runs the runner and the server as root (a server
    # that is run as root, as on SIFT, or a PoC's sshd stand-in); otherwise as
    # the user every container runs as.
    local user=$RUN_AS
    case "$(yaml_field "$f" run_as)" in
    '') ;;
    root) user=0:0 ;;
    *) echo "$f: run_as must be root" >&2; return 1 ;;
    esac
    # `data: <dataset> [...]` mounts prepared evidence too large for the repo
    # (data/evidence/<dataset>, from `./bench.sh prepare <dataset>`) read-only
    # at ${DATA}/<dataset>; `fuse: true` lets the server mount FUSE file
    # systems (ewfmount, vshadowmount) as on a SIFT host.
    local extra_args=() ds
    for ds in $(yaml_field "$f" data); do
        if [ ! -d "data/evidence/$ds" ] || [ -e "data/evidence/$ds/.preparing" ]; then
            echo "$f needs data/evidence/$ds: run ./bench.sh prepare $ds" >&2; return 1
        fi
        extra_args+=(-v "$ROOT/data/evidence/$ds:/data/$ds:ro")
    done
    case "$(yaml_field "$f" fuse)" in
    '' | false) ;;
    true) extra_args+=(--device /dev/fuse --cap-add SYS_ADMIN --security-opt apparmor=unconfined) ;;
    *) echo "$f: fuse must be true or false" >&2; return 1 ;;
    esac
    # `privileged: true` runs the container privileged (loop devices, LVM,
    # kernel mounts such as `mount -o loop`), for a server that mounts an image
    # itself; the network stays off as for every PoC without a model run.
    case "$(yaml_field "$f" privileged)" in
    '' | false) ;;
    true) extra_args+=(--privileged) ;;
    *) echo "$f: privileged must be true or false" >&2; return 1 ;;
    esac
    # `tmpfs: <size>` (such as 64k or 1m) mounts an empty folder of that size at
    # /full, ${FULL} in the PoC, for a write that fails because the disk is full.
    local tmpfs
    tmpfs=$(yaml_field "$f" tmpfs)
    case "$tmpfs" in
    '') ;;
    *[!0-9kmgKMG]* | [kmgKMG]*) echo "$f: tmpfs must be a size such as 64k or 1m" >&2; return 1 ;;
    *) extra_args+=(--tmpfs "/full:rw,size=$tmpfs,mode=1777") ;;
    esac
    local keep_args=()
    [ -n "$keep" ] && keep_args=(-e BENCH_KEEP_FILES="$keep")
    docker run --rm --entrypoint "" --user "$user" -e HOME=/tmp ${net_args[@]+"${net_args[@]}"} \
        ${extra_args[@]+"${extra_args[@]}"} \
        -e BENCH_IMAGE_ID="$(docker image inspect -f '{{.Id}}' "$image")" \
        -e BENCH_SERVER_CMD="$(server_cmd "$v")" ${model_args[@]+"${model_args[@]}"} \
        ${BENCH_MODEL_REPEAT:+-e BENCH_MODEL_REPEAT="$BENCH_MODEL_REPEAT"} \
        ${keep_args[@]+"${keep_args[@]}"} \
        -v "$ROOT/runner:/opt/bench-runner:ro" -v "$ROOT/pocs:/pocs:ro" -v "$ROOT/$dir:/out" \
        "$image" python3 -m bench poc "/$f" --out /out ${no_model:+"$no_model"} ${models:+--models "$models"}
}

# Options of poc and poc-all: [--no-model] [--models a,b], into no_model and models.
poc_options() {
    no_model=""; models=""
    while [ $# -gt 0 ]; do
        case "$1" in
        --no-model) no_model=--no-model ;;
        --models) models=${2:?--models needs a comma-separated list}; shift ;;
        *) echo "unknown option: $1" >&2; exit 1 ;;
        esac
        shift
    done
}

build() {
    local v=$1; shift
    # A variant with ON=<variant> is built on that variant's image
    # (build_overlay); the others from source by the server's Dockerfile.
    if grep -q '^ON=' "$(variant_file "$v")"; then build_overlay "$v" "$@"; return; fi
    # shellcheck disable=SC1090
    (TARGET=; set -a; . "$(variant_file "$v")"; set +a
     docker build "$@" -f "servers/$(variant_server "$v")/Dockerfile" \
        --build-arg BASE_IMAGE="$BASE_IMAGE" --build-arg REF="$REF" --build-arg PATCHES="$PATCHES" ${TARGET:+--target "$TARGET"} \
        -t "$(variant_image "$v")" .)
}

# An experiment with `harness: poc` runs one matrix PoC (`poc: <case-id>`) on
# each label's variant, with no model, and keeps each run under
# <results>/<label>/poc/run-<n>/. The PoC's checks are then judged with the
# experiment's defect_checks and normal_checks (results/summary.md).
run_poc_experiment() {
    local e=$1 yaml=$2; shift 2
    local f pairs out label v i n d keep labels=() repeat=1
    f=$(poc_file "$(yaml_field "$yaml" poc)")
    # keep_files: paths, separated by spaces, of files to keep after each run.
    keep=$(yaml_field "$yaml" keep_files | tr -s ' ' '\n')
    while [ $# -gt 0 ]; do
        case "$1" in
        --repeat) repeat=${2:?--repeat needs a number}; shift ;;
        --repeat=*) repeat=${1#--repeat=} ;;
        --scripted) ;;
        -*) echo "$yaml: option $1 does not apply to harness poc" >&2; return 1 ;;
        *) labels+=("$1") ;;
        esac
        shift
    done
    pairs=$(experiment_variants "$yaml")
    [ -n "$pairs" ] || { echo "$yaml lists no variants" >&2; return 1; }
    if [ ${#labels[@]} -eq 0 ]; then
        while read -r label _; do labels+=("$label"); done <<< "$pairs"
    fi
    out=$(results_dir "$e")
    for label in "${labels[@]}"; do
        v=$(awk -v l="$label" '$1 == l {print $2}' <<< "$pairs")
        [ -n "$v" ] || { echo "$yaml: no variant for label $label" >&2; return 1; }
        for ((i = 0; i < repeat; i++)); do
            n=1
            while [ -e "$out/$label/poc/run-$n" ]; do n=$((n + 1)); done
            d="$out/$label/poc/run-$n"
            mkdir -p "$d"
            echo "$e $label ($v) poc/run-$n"
            run_poc "$f" --no-model "" "$v" "$d" "$keep" || echo "$e: run-$n of $label failed" >&2
        done
    done
    in_tools env PYTHONPATH=runner python3 -m bench poc-exp-summary "$yaml" "$out"
}

# The PoC's model block asked on each label's variant (harness: poc). A batch is
# one PoC run with as many model runs as are still needed (BENCH_MODEL_REPEAT),
# in data/poc-exp/; its runs are imported under results/<label>/<model>/run-<n>/
# and the batch is removed. Batches go on until the label and model have
# --judged runs with a verdict (default 5), or --max-runs runs in all (default
# 8, the runs kept with the PoC included). The default model is
# claude-haiku-4-5; a larger --judged later adds runs after the ones there. A
# label on the PoC's own variant first takes the model runs kept with the PoC
# (pocs/.../runs/<commit>/model/<model>/), and in the end gives its runs back
# to the PoC as its model runs (poc-exp-adopt).
run_poc_exp_models() {
    local e=$1 yaml=$2; shift 2
    local f labels=() models=claude-haiku-4-5 judged=5 max=8 pairs keep commit own src label v m work n total k
    f=$(poc_file "$(yaml_field "$yaml" poc)")
    while [ $# -gt 0 ]; do
        case "$1" in
        --models) models=${2:?--models needs a comma-separated list}; shift ;;
        --judged) judged=${2:?--judged needs a number}; shift ;;
        --max-runs) max=${2:?--max-runs needs a number}; shift ;;
        -*) echo "unknown option: $1" >&2; return 1 ;;
        *) labels+=("$1") ;;
        esac
        shift
    done
    grep -q '^model:' "$f" || { echo "$f has no model block" >&2; return 1; }
    pairs=$(experiment_variants "$yaml")
    if [ ${#labels[@]} -eq 0 ]; then
        while read -r label _; do labels+=("$label"); done <<< "$pairs"
    fi
    keep=$(yaml_field "$yaml" keep_files | tr -s ' ' '\n')
    commit=$(yaml_field "$f" commit)
    own=$(yaml_field "$f" variant)
    for label in "${labels[@]}"; do
        v=$(awk -v l="$label" '$1 == l {print $2}' <<< "$pairs")
        [ -n "$v" ] || { echo "$yaml: no variant for label $label" >&2; return 1; }
        for m in ${models//,/ }; do
            src="$(dirname "$f")/runs/${commit:0:7}"
            if [ "$v" = "$own" ] && [ ! -d "$(results_dir "$e")/$label/$m" ] && [ -f "$src/model/$m/model.json" ]; then
                echo "$e $label $m: the PoC's kept runs ($src)"
                in_tools env PYTHONPATH=runner python3 -m bench poc-exp-import "$yaml" "$label" "$src" \
                    --model "$m" --judged "$judged" --source "$src/model/$m"
            fi
            while read -r n total < <(in_tools env PYTHONPATH=runner python3 -m bench poc-exp-judged "$yaml" "$label" "$m") &&
                [ "$n" -lt "$judged" ] && [ "$total" -lt "$max" ]; do
                k=$((judged - n))
                [ $((max - total)) -lt "$k" ] && k=$((max - total))
                work="data/poc-exp/$e/$label/$m/$(date -u +%Y%m%dT%H%M%SZ)"
                mkdir -p "$work"
                echo "$e $label ($v) $m: $k run(s); $n of $judged judged, $total of at most $max runs"
                BENCH_MODEL_REPEAT=$k run_poc "$f" "" "$m" "$v" "$work" "$keep" || echo "$e: a batch of $label $m failed" >&2
                if [ -f "$work/model/$m/model.json" ]; then
                    in_tools env PYTHONPATH=runner python3 -m bench poc-exp-import "$yaml" "$label" "$work" \
                        --model "$m" --judged "$judged" --source "poc-exp-models batch $(basename "$work") on $v"
                else
                    rm -rf "$work"; echo "$e: no model runs came back for $label $m; stopping" >&2; break
                fi
                rm -rf "$work"
            done
            read -r n total < <(in_tools env PYTHONPATH=runner python3 -m bench poc-exp-judged "$yaml" "$label" "$m")
            echo "$e $label $m: $n judged of $total runs"
        done
        # Runs on the PoC's own variant are the PoC's model runs too.
        if [ "$v" = "$own" ]; then
            in_tools env PYTHONPATH=runner python3 -m bench poc-exp-adopt "$yaml" "$label"
        fi
    done
    in_tools env PYTHONPATH=runner python3 -m bench poc-exp-summary "$yaml" "$(results_dir "$e")"
}

cmd=${1:-}; shift || true
case "$cmd" in
prepare)
    ds=${1:?dataset}
    case "$ds" in
    rhino-hunt) in_tools bash datasets/rhino-hunt/fetch.sh ;;
    nist-cftt-dfr) in_tools bash datasets/nist-cftt-dfr/fetch.sh ;;
    nist-hacking-case) in_tools bash datasets/nist-hacking-case/fetch.sh ;;
    nist-data-leakage) in_tools bash datasets/nist-data-leakage/fetch.sh ;;
    nist-data-leakage-triage) in_tools bash datasets/nist-data-leakage/make_triage.sh ;;
    synthetic-dns-smtp) in_tools python3 datasets/synthetic-dns-smtp/make_pcap.py data/evidence/synthetic-dns-smtp/sample.pcap ;;
    macos-unifiedlogs) in_tools bash datasets/macos-unifiedlogs/fetch.sh ;;
    szechuan-memory) in_tools bash datasets/szechuan-memory/fetch.sh ;;
    szechuan-prefetch) in_tools bash datasets/szechuan-prefetch/fetch.sh ;;
    findevil-samples)
        # A real Debian /etc, pinned by digest, to give one scenario a system's
        # size. Taken here because fetch.sh runs without Docker. Files Docker
        # writes into a running container are left out.
        mkdir -p data/raw/findevil-samples
        [ -s data/raw/findevil-samples/debian-etc.tar ] ||
            docker run --rm debian@sha256:734a72b3d6142a71993b4bc580ca01d8ca687f77a2c422d96a961d3376b179bc \
                tar -C / --exclude=etc/hostname --exclude=etc/hosts --exclude=etc/resolv.conf -cf - etc \
                > data/raw/findevil-samples/debian-etc.tar
        in_tools bash datasets/findevil-samples/fetch.sh ;;
    *) echo "unknown dataset: $ds" >&2; exit 1 ;;
    esac
    ;;
build)
    build "${1:?variant}"
    ;;
run)
    e=$(experiment_id "${1:?experiment}"); shift
    yaml=$(experiment_file "$e")
    if [ "$(yaml_field "$yaml" harness)" = poc ]; then
        run_poc_experiment "$e" "$yaml" "$@"
        exit
    fi
    c=$(yaml_field "$yaml" case)
    [ -f "cases/$c/case.yaml" ] || { echo "$yaml: no such case: $c (see cases/)" >&2; exit 1; }
    harness=$(yaml_field "$yaml" harness)
    labels=(); flags=(); repeat=1
    while [ $# -gt 0 ]; do
        case "$1" in
        --repeat) repeat=${2:?--repeat needs a number}; shift ;;
        --repeat=*) repeat=${1#--repeat=} ;;
        -*) flags+=("$1") ;;
        *) labels+=("$1") ;;
        esac
        shift
    done
    # Scripted calls run here for any experiment; model runs only for bench-runner
    # (mulder-investigate experiments use `investigate`).
    case " ${flags[*]-} " in
    *" --scripted "*) ;;
    *) [ "$harness" = bench-runner ] || { echo "$yaml: harness '$harness' is run with ./bench.sh investigate" >&2; exit 1; } ;;
    esac
    pairs=$(experiment_variants "$yaml")
    [ -n "$pairs" ] || { echo "$yaml lists no variants" >&2; exit 1; }
    if [ ${#labels[@]} -eq 0 ]; then
        while read -r l _; do labels+=("$l"); done <<< "$pairs"
    fi
    load_env
    out=$(results_dir "$e")
    mkdir -p "$out"
    for label in "${labels[@]}"; do
        v=$(echo "$pairs" | awk -v l="$label" '$1 == l {print $2}')
        [ -n "$v" ] || { echo "no label '$label' in $yaml (have: $(echo "$pairs" | cut -d' ' -f1 | xargs))" >&2; exit 1; }
        # Rebuilding is a cache hit unless the runner, patches or variant changed,
        # so a run never uses an image built from older runner code.
        build "$v" -q >/dev/null
        image=$(variant_image "$v")
        for i in $(seq 1 "$repeat"); do
            # Run as the host user, as `prepare` does, so results/ stays writable
            # and owned by that user on Linux too (the image's entrypoint would
            # switch to its own mulder user).
            docker run --rm --entrypoint "" --user "$RUN_AS" -e HOME=/tmp \
                --add-host=host.docker.internal:host-gateway \
                -e MODEL_BASE_URL="${MODEL_BASE_URL:-http://host.docker.internal:1234/v1}" \
                -e MODEL_NAME="${MODEL_NAME:-}" -e MODEL_API_KEY="${MODEL_API_KEY:-lm-studio}" \
                -e TEMPERATURE="${TEMPERATURE:-0}" -e MODEL_TIMEOUT_S="${MODEL_TIMEOUT_S:-900}" \
                -e MODEL_MAX_TOKENS="${MODEL_MAX_TOKENS:-8192}" \
                -e MODEL_REASONING_EFFORT="${MODEL_REASONING_EFFORT:-}" \
                -e BENCH_IMAGE_ID="$(docker image inspect -f '{{.Id}}' "$image")" \
                -e BENCH_SERVER_CMD="$(server_cmd "$v")" \
                -v "$ROOT/data/evidence:/evidence:ro" \
                -v "$ROOT/cases:/cases:ro" \
                -v "$ROOT/$out:/results" \
                "$image" \
                python3 -m bench run "/cases/$c/case.yaml" --variant "$v" --label "$label" --run-id "$i" \
                ${flags[@]+"${flags[@]}"} || echo "run $i of $label failed (exit $?)" >&2
        done
    done
    summarize "$e"
    ;;
summary)
    summarize "$(experiment_id "${1:?experiment}")"
    ;;
scan-claims)
    e=$(experiment_id "${1:?experiment}"); shift
    t=${1:?tool}; shift
    in_tools env PYTHONPATH=runner python3 -m bench scan-claims "experiments/$e" --tool "$t" --images "$@"
    ;;
review)
    e=$(experiment_id "${1:?experiment}")
    yaml=$(experiment_file "$e")
    c=$(yaml_field "$yaml" case)
    dir=$(results_dir "$e")
    [ -d "$dir" ] || { echo "no results for $e" >&2; exit 1; }
    reviewer=${REVIEWER:-}
    [ -n "$reviewer" ] || reviewer=$(git config user.name 2>/dev/null || true)
    docker run --rm -it --entrypoint "" --user "$RUN_AS" -e HOME=/tmp \
        -e PYTHONPATH=runner -v "$ROOT:/bench" -w /bench "$TOOLS_IMAGE" \
        python3 -m bench review "cases/$c/case.yaml" "$dir" --reviewer "$reviewer" \
        ${2:+--model "$2"}
    summarize "$e"
    ;;
investigate)
    e=$(experiment_id "${1:?experiment}"); shift
    dry=0; repeat=1; model=""; labels=()
    while [ $# -gt 0 ]; do
        case "$1" in
        --dry-run) dry=1 ;;
        --repeat) repeat=${2:?--repeat needs a number}; shift ;;
        --model) model=${2:?--model needs a model name}; shift ;;
        *) labels+=("$1") ;;
        esac
        shift
    done
    [ "$dry" = 0 ] || repeat=1
    set -- ${labels[@]+"${labels[@]}"}
    yaml=$(experiment_file "$e")
    harness=$(yaml_field "$yaml" harness)
    case "$harness" in
    mulder-investigate | claude-code) ;;
    *) echo "$yaml: harness '$harness' is not mulder-investigate or claude-code" >&2; exit 1 ;;
    esac
    [ -z "$model" ] || [ "$harness" = claude-code ] || { echo "--model is for the claude-code harness" >&2; exit 1; }
    c=$(yaml_field "$yaml" case)
    folder=$(yaml_field "cases/$c/case.yaml" evidence)
    [ -d "data/evidence/$folder" ] || { echo "no evidence in data/evidence/$folder; run ./bench.sh prepare first" >&2; exit 1; }
    [ ! -e "data/evidence/$folder/.preparing" ] || { echo "data/evidence/$folder is incomplete (prepare did not finish); run ./bench.sh prepare again" >&2; exit 1; }
    load_env
    if [ "$harness" = claude-code ]; then
        # Model and effort from harness_options (model: .., effort: ..).
        opts=$(in_tools env PYTHONPATH=runner python3 -m bench claude-args "$yaml" ${model:+--model "$model"})
        if [ "$dry" = 0 ] && [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && [ ! -f data/claude/.credentials.json ]; then
            echo "Claude Code is not signed in; run ./bench.sh login (or export CLAUDE_CODE_OAUTH_TOKEN)" >&2; exit 1
        fi
    else
        # Model flags from harness_options (models: {planner: .., executor: .., analyst: ..}, effort: ..).
        opts=$(in_tools env PYTHONPATH=runner python3 -m bench investigate-args "$yaml")
        auth=api-key
        if [ -z "${ANTHROPIC_API_KEY:-}" ] && [ -f data/claude/.credentials.json ]; then
            auth=login
        elif [ "$dry" = 0 ] && [ -z "${ANTHROPIC_API_KEY:-}" ] && echo "$opts" | grep -q claude-; then
            echo "ANTHROPIC_API_KEY is not set; export it in this shell (it is never written to a file)" >&2; exit 1
        fi
    fi
    pairs=$(experiment_variants "$yaml")
    [ $# -gt 0 ] || while read -r l _; do set -- "$@" "$l"; done <<< "$pairs"
    # Each label --repeat times in turn; every run is imported as the next run-<n>.
    queue=()
    for label in "$@"; do for ((i = 0; i < repeat; i++)); do queue+=("$label"); done; done
    for label in "${queue[@]}"; do
        v=$(echo "$pairs" | awk -v l="$label" '$1 == l {print $2}')
        [ -n "$v" ] || { echo "no label '$label' in $yaml" >&2; exit 1; }
        build "$v" -q >/dev/null
        # Another model gets its own working copy, so both can run at once.
        work="data/investigate/$e/$label${model:+-$model}"
        # One investigation per experiment and label at a time: a second one
        # would delete the working copy the first is reading.
        mkdir -p "data/investigate/$e"
        if ! mkdir "$work.lock" 2>/dev/null; then
            echo "$e $label is already running (remove $work.lock if it is not)" >&2; exit 1
        fi
        trap 'rmdir "$work.lock" 2>/dev/null' EXIT
        rm -rf "$work"; mkdir -p "$work/evidence" "$work/cases"
        cp -R "data/evidence/$folder" "$work/evidence/$folder"
        if [ "$harness" = claude-code ]; then
            claude_investigate "$e" "$label" "$v" "$yaml" "$c" "$folder" "$work" "$opts"
            rmdir "$work.lock"; trap - EXIT; continue
        fi
        in_tools env PYTHONPATH=runner python3 -m bench briefing "cases/$c/case.yaml" \
            "$work/evidence/$folder" "/evidence/$folder" --experiment "$yaml" >/dev/null
        cp "$work/evidence/$folder/MULDER.md" "$work/cases/MULDER.md"   # kept with the run
        echo "== $e $label [$v]: mulder investigate /evidence/$folder $c $opts"
        if [ "$dry" = 1 ]; then
            echo "   dry run: prepared $work (MULDER.md written); nothing started"
            rmdir "$work.lock"; trap - EXIT; continue
        fi
        # The image's own entrypoint and --privileged, as mulder documents; the
        # key is passed by name from this shell, not on the command line.
        # Without a key, Claude's own sign-in in data/claude/ is used.
        if [ "$auth" = login ]; then
            sign_in=(-e CLAUDE_CONFIG_DIR="$CLAUDE_CONFIG" -v "$ROOT/data/claude:$CLAUDE_CONFIG")
        else
            sign_in=(-e ANTHROPIC_API_KEY)
        fi
        # shellcheck disable=SC2086
        docker run --rm -t --privileged "${sign_in[@]}" \
            -v "$ROOT/$work/evidence:/evidence:ro" \
            -v "$ROOT/$work/cases:/home/mulder/.mulder/cases" \
            "$(variant_image "$v")" \
            mulder investigate "/evidence/$folder" "$c" $opts || echo "mulder investigate on $label exited with $?" >&2
        if [ -f "$work/cases/$c.report.md" ]; then
            "$0" import "$e" "$label" "$work/cases" "$c"
        else
            echo "no report in $work/cases; nothing imported (see $work/cases/orchestrator.log)" >&2
        fi
        rmdir "$work.lock"; trap - EXIT
    done
    ;;
import)
    e=$(experiment_id "${1:?experiment}"); label=${2:?label}; src=${3:?mulder cases dir}; cid=${4:?case id}
    run=${5:-}   # run-<n> to write; the next free one when not given
    yaml=$(experiment_file "$e")
    v=$(experiment_variants "$yaml" | awk -v l="$label" '$1 == l {print $2}')
    [ -n "$v" ] || { echo "no label '$label' in $yaml" >&2; exit 1; }
    base=$(sed -n 's/^BASE_IMAGE=\([^ #]*\).*/\1/p' "$(variant_file "$v")")
    # The variant image when `investigate` built it, else the release image.
    image_id=$(docker image inspect -f '{{.Id}}' "$(variant_image "$v")" 2>/dev/null \
        || docker image inspect -f '{{.Id}}' "$base" 2>/dev/null || true)
    in_tools env PYTHONPATH=runner python3 -m bench import-investigate "$yaml" "$label" "$src" "$cid" \
        ${image_id:+--image-id "$image_id"} ${run:+--run "$run"}
    summarize "$e"
    ;;
login)
    # Claude Code's own sign-in, in the image that runs it; it prints a URL to
    # open in a browser and asks for the code shown there.
    v=mulder-1.5.10-no-limit
    docker image inspect "$(variant_image "$v")" >/dev/null 2>&1 || build "$v" -q >/dev/null || return 1
    mkdir -p data/claude
    docker run --rm -it -e CLAUDE_CONFIG_DIR="$CLAUDE_CONFIG" -v "$ROOT/data/claude:$CLAUDE_CONFIG" \
        "$(variant_image "$v")" bash -c "$CLAUDE_BIN auth login && $CLAUDE_BIN auth status"
    ;;
check)
    if [ $# -eq 0 ]; then
        for f in experiments/*/experiment.yaml; do
            grep -qE '^scripted_expect:|^harness: *poc' "$f" && set -- "$@" "$(basename "$(dirname "$f")")"
        done
    fi
    failed=0
    rm -rf .check
    for e in "$@"; do
        e=$(experiment_id "$e")
        BENCH_CHECK_DIR=.check "$0" run "$e" --scripted >/dev/null 2>&1 || true
        if [ "$(yaml_field "$(experiment_file "$e")" harness)" = poc ]; then
            in_tools env PYTHONPATH=runner python3 -m bench poc-exp-check "$(experiment_file "$e")" ".check/$e" || failed=1
        else
            in_tools env PYTHONPATH=runner python3 -m bench check "$(experiment_file "$e")" ".check/$e" || failed=1
        fi
    done
    exit "$failed"
    ;;
poc-exp-models)
    e=$(experiment_id "${1:?experiment}"); shift
    yaml=$(experiment_file "$e")
    [ "$(yaml_field "$yaml" harness)" = poc ] || { echo "$yaml: poc-exp-models needs harness: poc" >&2; exit 1; }
    run_poc_exp_models "$e" "$yaml" "$@"
    ;;
poc)
    f=$(poc_file "${1:?case-id}"); shift
    poc_options "$@"
    run_poc "$f" "$no_model" "$models"
    ;;
poc-all)
    s=${1:?server}; n=0; shift
    poc_options "$@"
    for f in pocs/*/"$s"/*/poc.yaml; do
        [ -f "$f" ] || continue
        n=$((n + 1)); run_poc "$f" "$no_model" "$models" || echo "PoC failed to run: $f" >&2
    done
    [ "$n" -gt 0 ] || { echo "no PoCs for $s (see pocs/*/$s/)" >&2; exit 1; }
    ;;
poc-summary)
    in_tools env PYTHONPATH=runner python3 -m bench poc-summary pocs
    ;;
problem-names)
    python3 runner/bench/problem_names.py "${1:?matrix path}"
    ;;
*) usage ;;
esac
