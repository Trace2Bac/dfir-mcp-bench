# One agentic-dfir variant: agentic-dfir's source at REF with the listed
# patches, its MCP server packages (dfir_audit, dfir_mcp[stdio], dfir_corr)
# installed editable in their own virtualenv on top of BASE_IMAGE, at the
# versions in constraints.txt since agentic-dfir pins none. dfir_agent, its
# own agent loop, is not installed: the bench only talks to the MCP server.
# Installed editable, as its scripts/install.sh does, because dfir_mcp finds
# its Sigma rule pack (dfir_sigma/) relative to the source tree.
#
# agentic-dfir publishes no image. BASE_IMAGE is mulder's release image, used
# for what every claude-code run shares (the Claude Code binary bundled with
# its Claude Agent SDK, Python 3.12, uv and the entrypoint that runs as the
# mulder user) and for the SIFT tools agentic-dfir's adapters run: Volatility 3
# (vol), YARA (yara), Plaso, and Eric Zimmerman's tools under
# /opt/zimmermantools with the .NET runtime. mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/agentic-dfir/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/Juwon1405/agentic-dfir.git

# agentic-dfir resolves each SIFT tool by its SIFT Workstation name on PATH
# (sift_adapters/_common.py: _which). The base image has vol and yara under
# those names; Plaso is installed as log2timeline and psort, and the EZ Tools
# as .NET assemblies run with dotnet. These give them the SIFT names
# (log2timeline.py, psort.py, MFTECmd, ...) and change nothing else.
RUN set -eux; \
    ln -sf /usr/local/bin/log2timeline /usr/local/bin/log2timeline.py; \
    ln -sf /usr/local/bin/psort /usr/local/bin/psort.py; \
    for t in AmcacheParser MFTECmd PECmd EvtxeCmd/EvtxECmd RECmd/RECmd; do \
        dll=/opt/zimmermantools/$t.dll; test -f "$dll"; \
        printf '#!/bin/sh\nexec dotnet %s "$@"\n' "$dll" > "/usr/local/bin/${t##*/}"; \
        chmod 755 "/usr/local/bin/${t##*/}"; \
    done

COPY servers/agentic-dfir/patches/ /tmp/bench-patches/
COPY servers/agentic-dfir/constraints.txt /tmp/agentic-dfir-constraints.txt

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/agentic-dfir; \
    mv /tmp/src /opt/agentic-dfir; \
    uv venv -q /opt/agentic-dfir/.venv --python python3; \
    uv pip install -q --no-cache --python /opt/agentic-dfir/.venv/bin/python \
        -c /tmp/agentic-dfir-constraints.txt --build-constraint /tmp/agentic-dfir-constraints.txt \
        -e /opt/agentic-dfir/dfir_audit -e '/opt/agentic-dfir/dfir_mcp[stdio]' -e /opt/agentic-dfir/dfir_corr

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
