# One SAVVYDFIR-MCP variant: SAVVYDFIR-MCP's source at REF with the listed
# patches, its requirements.txt installed at the versions in constraints.txt
# into a virtualenv at <repo>/venv, as its install.sh does, on top of
# BASE_IMAGE. Like install.sh, the virtualenv is made with
# --system-site-packages, so that it sees the C-extension forensic library
# the base image's Python has (pyscca, which extract_prefetch imports).
# The server is a module run from the source tree (python -m
# sift_mcp.server, as its .mcp.json does); it has no package metadata.
#
# SAVVYDFIR-MCP publishes no image and targets a SANS SIFT Workstation.
# BASE_IMAGE is mulder's release image, used for what every claude-code run
# shares (the Claude Code binary bundled with its Claude Agent SDK, Python
# 3.12, uv and the entrypoint that runs as the mulder user) and for the SIFT
# tools the server runs: Volatility 3 (vol), The Sleuth Kit (mmls, fls, icat,
# istat), libewf (ewfmount, ewfverify, ewfinfo), libvshadow (vshadowinfo,
# vshadowmount), ntfs-3g, Plaso, YARA, Chainsaw (/opt/chainsaw, with its
# rules and mappings), Hayabusa (/opt/hayabusa; its rules are added below),
# the Sigma rules
# (/opt/sigma-rules), 7z, parted, losetup, and Eric Zimmerman's tools under
# /opt/zimmermantools with the .NET runtime. mulder itself is not used.
#
# Not installed: sudo. The server prefixes mount and fusermount with
# `sudo -n` only when /usr/bin/sudo exists; without it they run directly as
# the mulder user. Mounting fails either way in an unprivileged container.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/savvydfir-mcp/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/kismatkunwar89/SAVVYDFIR-MCP.git

# The SIFT paths and names the server runs that the base image has elsewhere
# or under other names. Each is a link or a two-line script and changes
# nothing else:
# - /usr/bin/dotnet (AppCompatCacheParser and rla are run by that path).
# - /usr/bin/ewfmount (run by that path; the base image built libewf into
#   /usr/local/bin). /usr/bin/ntfs-3g is already there (Ubuntu's ntfs-3g).
# - log2timeline.py, psort.py and pinfo.py, Plaso's SIFT names.
# - The EZ Tools as SIFT's wrapper scripts in /usr/local/bin (EvtxECmd,
#   MFTECmd, ...), which the server prefers over `dotnet <dll>`.
RUN set -eux; \
    ln -s /usr/local/share/dotnet/dotnet /usr/bin/dotnet; \
    ln -s /usr/local/bin/ewfmount /usr/bin/ewfmount; \
    for t in log2timeline psort pinfo; do ln -s "/usr/local/bin/$t" "/usr/local/bin/$t.py"; done; \
    for t in PECmd AmcacheParser AppCompatCacheParser MFTECmd LECmd JLECmd SBECmd RBCmd SrumECmd \
             EvtxeCmd/EvtxECmd RECmd/RECmd; do \
        dll=/opt/zimmermantools/$t.dll; test -f "$dll"; \
        printf '#!/bin/sh\nexec dotnet %s "$@"\n' "$dll" > "/usr/local/bin/${t##*/}"; \
        chmod 755 "/usr/local/bin/${t##*/}"; \
    done; \
    test -f /opt/zimmermantools/RECmd/BatchExamples/DFIRBatch.reb

# rla (Eric Zimmerman's Registry hive transaction log replayer), which the
# server runs as `/usr/bin/dotnet /opt/zimmermantools/rla.dll` before
# parsing a hive (extract_shimcache, the registry tools). The base image's EZ
# Tools lack it. EZ publishes only its current build, unversioned; this is
# the .NET 10 build of 2026-10-25, inside the analysis period, checked by its
# hash so that a newer upload fails the build instead of changing it.
RUN set -eux; \
    curl -fsSL -o /tmp/rla.zip https://download.ericzimmermanstools.com/net/rla.zip; \
    echo "d809a2cf3054e503d84cbfb2659743f8364292dd07b7ddd4e296bd4a32efa0aa  /tmp/rla.zip" | sha256sum -c -; \
    python3 -c 'import zipfile; zipfile.ZipFile("/tmp/rla.zip").extractall("/opt/zimmermantools")'; \
    rm /tmp/rla.zip; \
    dotnet /opt/zimmermantools/rla.dll --help >/dev/null 2>&1 || dotnet /opt/zimmermantools/rla.dll --version

# Hayabusa's rules, which hayabusa_hunt reads from /opt/hayabusa/rules (and
# its rules config from /opt/hayabusa/rules/config). The base image has the
# hayabusa binary with an empty rules folder; on SIFT the rules come with
# `hayabusa update-rules`, a clone of hayabusa-rules. This is that
# repository at 610b16b, its last commit before the analysed commit's day
# (2026-09-24).
RUN set -eux; \
    rm -rf /tmp/hr; \
    git init -q /tmp/hr; \
    git -C /tmp/hr remote add origin https://github.com/Yamato-Security/hayabusa-rules.git; \
    git -C /tmp/hr fetch -q --depth 1 origin 610b16b3421aa1260e48d69df7b202a281d816d9; \
    git -C /tmp/hr checkout -q --detach FETCH_HEAD; \
    rm -rf /tmp/hr/.git /opt/hayabusa/rules; \
    mv /tmp/hr /opt/hayabusa/rules; \
    test -f /opt/hayabusa/rules/config/channel_abbreviations.txt

# The case and evidence folders install.sh creates and gives to the user
# that runs the server (OUTPUT_BASE=/cases and EVIDENCE_BASE=/evidence in its
# .mcp.json; several tools write under /cases by that path).
RUN mkdir -p /cases/analysis /cases/exports /cases/reports /evidence/disk /evidence/memory \
    && chown -R mulder:mulder /cases /evidence

COPY servers/savvydfir-mcp/patches/ /tmp/bench-patches/
COPY servers/savvydfir-mcp/constraints.txt /tmp/savvydfir-mcp-constraints.txt

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/savvydfir-mcp; \
    mv /tmp/src /opt/savvydfir-mcp; \
    uv venv -q --system-site-packages /opt/savvydfir-mcp/venv --python python3; \
    uv pip install -q --no-cache --python /opt/savvydfir-mcp/venv/bin/python \
        -c /tmp/savvydfir-mcp-constraints.txt -r /opt/savvydfir-mcp/requirements.txt; \
    /opt/savvydfir-mcp/venv/bin/python -c 'import fastmcp, pydantic, pandas, pyscca, mitreattack, asteval'

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation
