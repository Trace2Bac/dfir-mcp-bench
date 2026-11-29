# One VolPilot variant: VolPilot's source at REF with the listed patches, its
# locked dependencies (uv.lock, Volatility 3 2.28.0 as a library) installed
# with `uv sync --frozen --extra full` into its own virtualenv on top of
# BASE_IMAGE, as its README installs it (Python 3.12, the "full" extra that
# unlocks hashdump, lsadump, cachedump, vadyarascan, mftscan and the
# direct/indirect system call plugins). The server is mcp_server.py, run from
# the source tree as its README does (`uv run --no-sync python mcp_server.py`,
# the virtualenv's python here); it calls Volatility 3 in process and runs no
# external program.
#
# The lock is VolPilot's own, so no constraints file is added. On arm64 one
# locked package is left out: leechcorepyc (PCILeech acquisition, pulled in by
# volatility3[full] for parity; VolPilot's pyproject.toml notes that no
# Windows plugin it wraps uses it). It has wheels only for x86_64 Linux and
# Windows, and its sdist does not build on aarch64 Linux. On amd64 the whole
# lock is installed.
#
# Volatility's symbol folders (volatility3/symbols and
# volatility3/framework/symbols in the virtualenv) are left writable by every
# user, as they are for the user who runs `uv sync` in a normal install:
# Volatility caches the Windows symbol tables it builds from downloaded PDBs
# there, and a PoC can place a symbol table there. No symbol pack is added and
# nothing is downloaded at run time: the bench's server command points
# http(s)_proxy at a closed port, so a PDB download from Microsoft's symbol
# server fails (a PoC can point it at a stand-in instead).
#
# VolPilot publishes no image. BASE_IMAGE is mulder's release image, used for
# what every claude-code run shares (the Claude Code binary bundled with its
# Claude Agent SDK, Python 3.12, uv and the entrypoint that runs as the mulder
# user). mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/volpilot/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/cpuu/VolPilot.git
ARG TARGETARCH

COPY servers/volpilot/patches/ /tmp/bench-patches/

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/volpilot; \
    mv /tmp/src /opt/volpilot; \
    cd /opt/volpilot; \
    case "$TARGETARCH" in \
        amd64) skip= ;; \
        arm64) skip="--no-install-package leechcorepyc" ;; \
        *) echo "unsupported arch $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    UV_PROJECT_ENVIRONMENT=/opt/volpilot/.venv uv sync -q --frozen --no-cache --python python3.12 \
        --extra full $skip; \
    V=$(/opt/volpilot/.venv/bin/python -c 'import os, volatility3; print(os.path.dirname(volatility3.__file__))'); \
    mkdir -p "$V/symbols" "$V/framework/symbols"; \
    chmod -R a+rwX "$V/symbols" "$V/framework/symbols"; \
    /opt/volpilot/.venv/bin/python -c 'import volatility3.framework, yara, capstone, Crypto, mcp.server.fastmcp; from volatility3.framework import constants; assert constants.VERSION_MAJOR == 2 and constants.VERSION_MINOR == 28, constants.PACKAGE_VERSION'

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
