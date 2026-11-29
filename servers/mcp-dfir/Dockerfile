# One mcp-dfir variant: mcp-dfir's source at REF with the listed patches,
# installed editable with its requirements in its own virtualenv on top of
# BASE_IMAGE, at the versions in constraints.txt since mcp-dfir pins none.
# Installed editable so the server imports the analysed source; its entry
# point is the mcp-dfir script pyproject.toml declares.
#
# mcp-dfir runs no forensic program itself: it starts a container of its
# forensics image (androsh7/forensics-docker:0.1.2, built from the Dockerfile
# in its repository) with the docker CLI and runs every command in it
# (docker_manager.py). The bench has no Docker daemon inside a run, so:
#
# - The "sidecar" stage is that image's file system, copied to
#   /opt/mcp-dfir-sidecar/rootfs. On amd64 it is the published image itself
#   (androsh7/forensics-docker:0.1.2, pinned by digest). The published image
#   is amd64 only, so on arm64 it is rebuilt from mcp-dfir's own Dockerfile at
#   REF, pinned to what the published image holds: python 3.12.13-slim (Debian
#   trixie), the Debian binutils and sleuthkit versions in it, Volatility 3 at
#   the commit it cloned (9424c3a, develop on 2026-04-11, 2.28.x) and its
#   Python packages (sidecar-constraints.txt). The mount points docker would
#   create (/evidence, /analysis, /symbols, /artifacts) are added in both.
# - /usr/local/bin/docker is servers/mcp-dfir/docker.py, a stand-in for the
#   docker CLI calls python_on_whales makes (inspect, run, start, exec, stop,
#   rm): it runs each command in that file system with proot, the case's
#   folders bound at /evidence, /analysis, /symbols and /artifacts. Its
#   docstring lists what it cannot reproduce (read-only volumes, --network none).
#
# The two download tools (download_windows_symbol, search_linux_symbols,
# download_linux_symbol) call msdl.microsoft.com and raw.githubusercontent.com
# from the server process; nothing for them is installed (PoCs serve them).
#
# mcp-dfir publishes no image of the server. BASE_IMAGE is mulder's release
# image, used for what every claude-code run shares (the Claude Code binary
# bundled with its Claude Agent SDK, Python 3.12, uv and the entrypoint that
# runs as the mulder user). mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/mcp-dfir/variants/<variant>.env.

ARG BASE_IMAGE
ARG REF
ARG TARGETARCH

# amd64: the published forensics image (its only platform), as mcp-dfir runs it.
FROM androsh7/forensics-docker:0.1.2@sha256:85239eb962eb444609d7e85d75d030f23dd249c87caabbb2fab3bd9b711bf2f3 AS sidecar-amd64

# arm64: the forensics image as mcp-dfir's Dockerfile builds it, with its
# unpinned inputs pinned (see above). Same steps, user and paths; only the
# versions are fixed. python:3.12.13-slim is the index (multi-platform) digest.
# leechcorepyc (in Volatility 3's "full" extra, for reading live memory
# through LeechCore/PCILeech devices) publishes x86_64 wheels only, and its
# sdist needs a C toolchain the slim image lacks; on other platforms the rest
# of the extra is installed without it. No tool here reads live memory: every
# command takes a file under /evidence.
FROM python:3.12.13-slim@sha256:229a2c5bfa27522db7815ea81f9bed70af17ccb9de9fc7ad142b1877b5830d36 AS sidecar-arm64

ARG VOLATILITY3_COMMIT=9424c3a601edac0cb2c21d064a7e737c8741aa94

ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_NO_CACHE_DIR=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV VOLATILITY_SYMBOLS=/usr/local/lib/python3.12/site-packages/volatility3/symbols

WORKDIR /tools

COPY servers/mcp-dfir/sidecar-constraints.txt /tmp/sidecar-constraints.txt

RUN apt-get update -y && apt-get install -y --no-install-recommends \
    binutils=2.44-3 \
    sleuthkit=4.12.1+dfsg-3 \
    git \
&& rm -rf /var/lib/apt/lists/*

RUN PIP_CONSTRAINT=/tmp/sidecar-constraints.txt pip install --upgrade pip setuptools wheel \
&& git clone https://github.com/volatilityfoundation/volatility3.git \
&& cd volatility3 \
&& git checkout -q "$VOLATILITY3_COMMIT" \
&& if [ "$(dpkg --print-architecture)" = amd64 ]; then \
       PIP_CONSTRAINT=/tmp/sidecar-constraints.txt pip install -e ".[full]"; \
   else \
       PIP_CONSTRAINT=/tmp/sidecar-constraints.txt pip install -e . yara-python capstone pycryptodome pillow; \
   fi \
&& printf '#!/bin/bash\npython3 /tools/volatility3/vol.py "$@"\n' > /usr/local/bin/vol \
&& chmod +x /usr/local/bin/vol \
&& printf '#!/bin/bash\npython3 /tools/volatility3/volatility3/framework/symbols/windows/pdbconv.py "$@"\n' > /usr/local/bin/pdbconv \
&& chmod +x /usr/local/bin/pdbconv \
&& apt-get remove -y git \
&& rm /tmp/sidecar-constraints.txt

RUN useradd -m -d /tools analyst \
&& chown -R analyst:analyst /tools

FROM sidecar-${TARGETARCH} AS sidecar

# proot 5.4.0, built from source on BASE_IMAGE: Ubuntu 22.04's proot (5.1.0)
# kills every process it starts with SIGSEGV on arm64 (tested on Docker
# Desktop's kernel), and 5.4.0 is the release current on the analysis date.
# Built the same way on amd64, so both platforms run the same proot.
FROM ${BASE_IMAGE} AS proot

ARG PROOT_COMMIT=bd5a5f63d72f8210d8cee76195eb9f0749e5bd70

RUN set -eux; \
    apt-get update -qq; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        gcc libc6-dev make pkg-config libtalloc-dev >/dev/null; \
    rm -rf /tmp/proot; \
    git init -q /tmp/proot; \
    git -C /tmp/proot remote add origin https://github.com/proot-me/proot.git; \
    git -C /tmp/proot fetch -q --depth 1 origin "$PROOT_COMMIT"; \
    git -C /tmp/proot checkout -q --detach FETCH_HEAD; \
    make -s -C /tmp/proot/src loader.elf build.h; \
    make -s -C /tmp/proot/src proot; \
    install -m 755 /tmp/proot/src/proot /usr/local/bin/proot; \
    /usr/local/bin/proot -r / true

FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/Androsh7/mcp_dfir.git

COPY --from=sidecar / /opt/mcp-dfir-sidecar/rootfs/
COPY servers/mcp-dfir/sidecar-config.json /opt/mcp-dfir-sidecar/config.json
COPY servers/mcp-dfir/docker.py /usr/local/bin/docker
COPY --from=proot /usr/local/bin/proot /usr/local/bin/proot

RUN set -eux; \
    apt-get update -qq; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends libtalloc2 >/dev/null; \
    rm -rf /var/lib/apt/lists/*; \
    mkdir -p /opt/mcp-dfir-sidecar/rootfs/evidence /opt/mcp-dfir-sidecar/rootfs/analysis \
        /opt/mcp-dfir-sidecar/rootfs/symbols /opt/mcp-dfir-sidecar/rootfs/artifacts; \
    sed -i '1i #!/usr/bin/python3 -I' /usr/local/bin/docker; \
    chmod 755 /usr/local/bin/docker

COPY servers/mcp-dfir/patches/ /tmp/bench-patches/
COPY servers/mcp-dfir/constraints.txt /tmp/mcp-dfir-constraints.txt

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/mcp-dfir; \
    mv /tmp/src /opt/mcp-dfir; \
    uv venv -q /opt/mcp-dfir/.venv --python python3; \
    uv pip install -q --no-cache --python /opt/mcp-dfir/.venv/bin/python \
        -c /tmp/mcp-dfir-constraints.txt --build-constraint /tmp/mcp-dfir-constraints.txt \
        -e /opt/mcp-dfir; \
    /opt/mcp-dfir/.venv/bin/python -c 'import mcp_dfir.runner, python_on_whales'

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
