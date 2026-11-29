# One protocol-siftpp variant: protocol-siftpp's source at REF with the listed
# patches, its locked dependencies (uv.lock: mcp 1.27.2, Volatility 3 2.28.0)
# installed with `uv sync --frozen --no-dev` into its own virtualenv on top of
# BASE_IMAGE, as its own Dockerfile does. The MCP server is the siftpp-mcp
# entry point (protocol_siftpp.mcp_server.server:main), run on stdio as its
# Investigator/Skeptic agents run it.
#
# The lock is protocol-siftpp's own, so no constraints file is added. One
# locked package is left out: anthropic, the API client of the bundled
# orchestrator (siftpp-investigate and the other agent commands), which needs
# an API key and which the MCP server does not import. The orchestrator's
# code stays in the package but cannot run.
#
# The server runs one program: Volatility 3's `vol`, from the virtualenv
# (next to sys.executable) before PATH. Volatility's symbol folders
# (volatility3/symbols and volatility3/framework/symbols in the virtualenv)
# are left writable by every user, as they are for the user who runs
# `uv sync` in a normal install: Volatility caches the Windows symbol tables
# it builds from downloaded PDBs there, and a PoC can place a symbol table
# there. No symbol pack is added and nothing is downloaded at run time: the
# bench's server command points http(s)_proxy at a closed port, so a PDB
# download from Microsoft's symbol server fails (a PoC can point it at a
# stand-in instead, or set SIFTPP_VOL_OFFLINE=1 as the server allows).
#
# protocol-siftpp's own image (its Dockerfile, python3.12-bookworm-slim) only
# runs its demo. BASE_IMAGE is mulder's release image, used for what every
# claude-code run shares (the Claude Code binary bundled with its Claude
# Agent SDK, Python 3.12, uv and the entrypoint that runs as the mulder
# user). mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/protocol-siftpp/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/tupils1/protocol-siftpp.git

COPY servers/protocol-siftpp/patches/ /tmp/bench-patches/

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/protocol-siftpp; \
    mv /tmp/src /opt/protocol-siftpp; \
    cd /opt/protocol-siftpp; \
    UV_PROJECT_ENVIRONMENT=/opt/protocol-siftpp/.venv uv sync -q --frozen --no-cache --no-dev --python python3.12 \
        --no-install-package anthropic; \
    V=$(/opt/protocol-siftpp/.venv/bin/python -c 'import os, volatility3; print(os.path.dirname(volatility3.__file__))'); \
    mkdir -p "$V/symbols" "$V/framework/symbols"; \
    chmod -R a+rwX "$V/symbols" "$V/framework/symbols"; \
    test -x /opt/protocol-siftpp/.venv/bin/vol; \
    test -x /opt/protocol-siftpp/.venv/bin/siftpp-mcp; \
    /opt/protocol-siftpp/.venv/bin/python -c 'import protocol_siftpp.mcp_server.server, mcp.server.fastmcp; from volatility3.framework import constants; assert constants.VERSION_MAJOR == 2 and constants.VERSION_MINOR == 28, constants.PACKAGE_VERSION'

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
