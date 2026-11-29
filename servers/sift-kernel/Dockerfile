# One sift-kernel variant: sift-kernel's source at REF with the listed
# patches, its npm dependencies installed from its package-lock.json with
# `npm ci`, run with tsx as its README does (npx tsx src/index.ts), on top of
# BASE_IMAGE.
#
# sift-kernel publishes no image and is a TypeScript server for a SIFT
# Workstation. BASE_IMAGE is mulder's release image, used for what every
# claude-code run shares (the Claude Code binary bundled with its Claude
# Agent SDK, Python 3.12, uv and the entrypoint) and for the SIFT tools the
# server runs by name (src/adapters/process-executor.ts, ALLOWED_BINARIES):
# The Sleuth Kit, Plaso (log2timeline, psort), evtx_dump, Volatility 3 (vol),
# YARA, tshark, hashdeep, foremost, bulk_extractor, strings, ewfmount,
# ewfverify, affuse, qemu-nbd, and Eric Zimmerman's tools under
# /opt/zimmermantools with the .NET runtime. mulder itself is not used.
#
# The server looks each tool up on a PATH it builds itself:
# /usr/local/bin, $HOME/.cargo/bin, $HOME/.local/bin, /opt/volatility3, then
# the process's PATH.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/sift-kernel/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/Sathvik-1007/sift-kernel.git
ARG TARGETARCH

# Node.js 22, the LTS line the server's @types/node (22.10.0) targets
# (package.json engines: >=18). v22.22.3 is the last 22.x release before the
# analysed commit's day (ea51bec, 2026-06-16). better-sqlite3 11.10.0 ships a
# prebuilt binary for it, so no compiler is needed.
RUN set -eux; \
    case "$TARGETARCH" in \
        arm64) a=arm64; sum=1c4a9933a5e45bc88f54f70b5f91232c127ec49f1a5989d23fb85824c7adf9b7 ;; \
        amd64) a=x64; sum=2e5d13569282d016861fae7c8f935e741693c269101a5bebcf761a5376d1f99f ;; \
        *) echo "unsupported arch $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/node.tar.xz "https://nodejs.org/dist/v22.22.3/node-v22.22.3-linux-$a.tar.xz"; \
    echo "$sum  /tmp/node.tar.xz" | sha256sum -c -; \
    mkdir -p /opt/node; \
    tar -xJf /tmp/node.tar.xz -C /opt/node --strip-components 1; \
    rm /tmp/node.tar.xz; \
    /opt/node/bin/node --version
ENV PATH=/opt/node/bin:${PATH}

# Tools the server runs that the base image lacks, from Ubuntu 22.04:
# - evtxexport (libevtx-utils), the fallback of evtx_dump.
# - esedbexport (libesedb-utils), run by parse_srum.
# - rip.pl (regripper), the fallback of regipy-plugins-run. Debian's package
#   installs it as /usr/bin/regripper; it is linked under the SIFT name.
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        libevtx-utils libesedb-utils regripper >/dev/null \
    && rm -rf /var/lib/apt/lists/* \
    && { command -v rip.pl >/dev/null || ln -s "$(command -v regripper)" /usr/local/bin/rip.pl; }

# evtx_dump, which parse_event_log, search_events and parse_powershell_logs
# run as `evtx_dump -o jsonl <file>`: the Rust tool (omerbenamram/evtx) the
# server expects (process-executor.ts: "evtx_dump from cargo install evtx").
# The base image's /usr/local/bin/evtx_dump is a python-evtx entry script
# that fails on import (no module "scripts"), and /usr/local/bin comes first
# on the PATH the server builds, so the Rust binary replaces it there.
# v0.12.2 is the last release before the analysed commit's day (ea51bec,
# 2026-06-16); the official release assets, checked by their sha256.
RUN set -eux; \
    case "$TARGETARCH" in \
        arm64) a=aarch64; sum=50fcb8d316351c7a2c9f6d610ae3f9932b8f6c0ecf87f1e3756630963e263a96 ;; \
        amd64) a=x86_64; sum=c33c111c9832cff5b91dfca6fece51d603181a42dfb56f0ed0a25669f2600df9 ;; \
        *) echo "unsupported arch $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/evtx_dump "https://github.com/omerbenamram/evtx/releases/download/v0.12.2/evtx_dump-v0.12.2-$a-unknown-linux-gnu"; \
    echo "$sum  /tmp/evtx_dump" | sha256sum -c -; \
    install -m 755 /tmp/evtx_dump /usr/local/bin/evtx_dump; \
    rm /tmp/evtx_dump; \
    evtx_dump --version

# regipy-plugins-run, which the registry and execution_artifacts operations
# run: regipy[cli] in its own virtualenv at the versions in constraints.txt,
# linked onto PATH.
COPY servers/sift-kernel/constraints.txt /tmp/sift-kernel-constraints.txt
RUN set -eux; \
    uv venv -q /opt/regipy --python python3; \
    uv pip install -q --no-cache --python /opt/regipy/bin/python \
        -c /tmp/sift-kernel-constraints.txt 'regipy[cli]'; \
    ln -s /opt/regipy/bin/regipy-plugins-run /usr/local/bin/regipy-plugins-run

# The EZ Tools the server runs by their SIFT names (PECmd, MFTECmd, ...):
# the image has them as .NET assemblies run with dotnet, so each name is a
# script in /usr/local/bin, where SIFT has them, that runs its assembly.
RUN set -eux; \
    for t in PECmd AmcacheParser AppCompatCacheParser MFTECmd LECmd JLECmd SBECmd RBCmd SrumECmd \
             EvtxeCmd/EvtxECmd RECmd/RECmd; do \
        dll=/opt/zimmermantools/$t.dll; test -f "$dll"; \
        printf '#!/bin/sh\nexec dotnet %s "$@"\n' "$dll" > "/usr/local/bin/${t##*/}"; \
        chmod 755 "/usr/local/bin/${t##*/}"; \
    done

COPY servers/sift-kernel/patches/ /tmp/bench-patches/

# Its npm dependencies exactly as its package-lock.json lists them. Plain
# `npm ci` refuses that lock file: vite 7.3.5 (under vitest, a dev
# dependency) has an optional peer @types/node ^20.19.0 || >=22.12.0, which
# the locked @types/node 22.10.0 does not meet, so npm wants to add a newer
# one. --legacy-peer-deps installs the locked tree as it is; @types/node only
# carries type declarations, which tsx does not check.

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/sift-kernel; \
    mv /tmp/src /opt/sift-kernel; \
    cd /opt/sift-kernel; \
    npm ci --legacy-peer-deps --no-audit --no-fund --loglevel=error; \
    rm -rf /root/.npm; \
    node -e 'require("better-sqlite3")(":memory:").close()'

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation
