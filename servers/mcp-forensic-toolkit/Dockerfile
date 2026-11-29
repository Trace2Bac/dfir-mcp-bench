# One mcp-forensic-toolkit variant: its source at REF with the listed
# patches, installed with `uv sync --frozen` from the repository's uv.lock
# (mcp 1.9.3, python-dotenv 1.1.0, ...) on the Python of its .python-version
# (3.11.9, a uv-managed build fetched here), plus the MCP CLI (mcp[cli] at
# the versions in constraints.txt), which its README runs the server with:
# `mcp run /path/to/mcp_forensic_toolkit/server.py`. The package is installed
# editable, so the server runs from the analysed source.
#
# The server reads SAFE_BASE from its environment (or a .env file; none is
# written) and, on Linux, the host's /var/log/syslog. That file is fixed in
# the code. Here /var/log/syslog is a link to /tmp/mcp-forensic-toolkit/syslog,
# which does not exist until the bench's server command links it to a log
# sample (see server_cmd in bench.sh); without one it reads as missing, as on a
# host with no syslog file. macOS's `log show` branch is not reached in Linux.
#
# The server runs no external program on Linux and calls no outside service.
#
# mcp-forensic-toolkit publishes no image. BASE_IMAGE is mulder's release
# image, used for what every claude-code run shares (the Claude Code binary
# bundled with its Claude Agent SDK, Python 3.12, uv and the entrypoint that
# runs as the mulder user). mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/mcp-forensic-toolkit/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/axdithyaxo/mcp-forensic-toolkit.git

COPY servers/mcp-forensic-toolkit/patches/ /tmp/bench-patches/
COPY servers/mcp-forensic-toolkit/constraints.txt /tmp/mft-constraints.txt

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/mcp-forensic-toolkit; \
    mv /tmp/src /opt/mcp-forensic-toolkit; \
    cd /opt/mcp-forensic-toolkit; \
    export UV_PYTHON_INSTALL_DIR=/opt/uv-python UV_PROJECT_ENVIRONMENT=/opt/mcp-forensic-toolkit/.venv; \
    uv sync -q --frozen --no-cache --no-dev --managed-python; \
    uv pip install -q --no-cache --python /opt/mcp-forensic-toolkit/.venv/bin/python \
        -c /tmp/mft-constraints.txt 'mcp[cli]==1.9.3'; \
    chmod -R a+rX /opt/uv-python; \
    /opt/mcp-forensic-toolkit/.venv/bin/python -c 'import sys, typer, mcp.cli, mcp_forensic_toolkit; assert sys.version_info[:3] == (3, 11, 9), sys.version'; \
    /opt/mcp-forensic-toolkit/.venv/bin/mcp version; \
    test ! -e /var/log/syslog; \
    ln -s /tmp/mcp-forensic-toolkit/syslog /var/log/syslog

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
