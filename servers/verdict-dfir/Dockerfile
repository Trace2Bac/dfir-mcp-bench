# One verdict-dfir variant: verdict-dfir's source at REF with the listed
# patches, on top of BASE_IMAGE. verdict-dfir is two MCP servers that its
# .mcp.json starts side by side over stdio: findevil-mcp (Rust, services/mcp)
# and findevil-agent-mcp (Python, services/agent_mcp wrapping
# services/agent). Both are built here as the repository's own container
# backend does (docker/dfir.Dockerfile: the Rust binary at
# target/release/findevil-mcp, uv's environment in services/agent_mcp), and
# servers/verdict-dfir/mux.py serves them to the bench as one stdio server.
# Its other .mcp.json entries (n8n, playwright, puppeteer, qmd) are
# convenience servers fetched with npx, not part of verdict-dfir, and are not
# set up.
#
# verdict-dfir publishes no image. BASE_IMAGE is mulder's release image, used
# for what every claude-code run shares (the Claude Code binary bundled with
# its Claude Agent SDK, Python 3.12, uv and the entrypoint) and for SIFT tools
# findevil-mcp runs: The Sleuth Kit (fls, icat, mmls), libewf (ewfmount),
# libvshadow (vshadowinfo, vshadowmount), tshark, zeek, suricata, nfdump,
# bulk_extractor, Plaso, journalctl, last, and Eric Zimmerman's tools under
# /opt/zimmermantools with the .NET 10 runtime. mulder itself is not used.
#
# findevil-mcp finds every tool by an environment variable or else on PATH
# (no fixed path); the variables are set below to the tools installed for it,
# as docker/dfir.Dockerfile sets them. Where that file pins a version
# (Volatility 3, Hayabusa, Velociraptor), the same version is installed here
# beside the base image's own, which mulder uses.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/verdict-dfir/variants/<variant>.env.

ARG BASE_IMAGE

# ---------------------------------------------------------------------------
# Build stage: findevil-mcp with the pinned Rust toolchain, and mac_apt's
# environment (its requirements compile C extensions).
# ---------------------------------------------------------------------------
FROM ${BASE_IMAGE} AS build

# apt reads the base image's third-party lists except zeek.list: an expired key
# on that repository fails the whole update, and python3.12-dev comes from the
# deadsnakes list (as in servers/regipy/Dockerfile).

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/TimothyVang/verdict-dfir.git

RUN mkdir -p /tmp/apt-parts && cp /etc/apt/sources.list.d/*.list /tmp/apt-parts/ \
    && rm -f /tmp/apt-parts/zeek.list \
    && apt-get -o Dir::Etc::SourceParts=/tmp/apt-parts update -qq \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Dir::Etc::SourceParts=/tmp/apt-parts install -y -qq --no-install-recommends \
        build-essential pkg-config python3.12-dev zlib1g-dev >/dev/null \
    && rm -rf /var/lib/apt/lists/* /tmp/apt-parts

# Rust 1.88.0, the toolchain rust-toolchain.toml pins at the analysed commit
# (and docker/dfir.Dockerfile installs), minimal profile.
ENV RUSTUP_HOME=/opt/rust/rustup CARGO_HOME=/opt/rust/cargo PATH=/opt/rust/cargo/bin:${PATH}
RUN set -eux; \
    curl -fsSL https://sh.rustup.rs | sh -s -- -y -q --profile minimal --default-toolchain 1.88.0 --no-modify-path; \
    rustc --version

COPY servers/verdict-dfir/patches/ /tmp/bench-patches/

# The source at REF. cargo builds findevil-mcp with the crate versions in
# Cargo.lock (--locked) and the toolchain rust-toolchain.toml names.
RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    mv /tmp/src /opt/verdict-dfir; \
    cd /opt/verdict-dfir; \
    rustc --version | grep -q '^rustc 1\.88\.0 '; \
    cargo build -q --release --locked -p findevil-mcp; \
    test -x target/release/findevil-mcp

# Hayabusa 2.19.0 for 64-bit Arm, built from its v2.19.0 tag with its
# Cargo.lock: the release's lin-aarch64-gnu asset holds an x86-64 binary, so
# there is no Arm build to download. x86-64 uses the release binary (below).
ARG TARGETARCH
RUN set -eux; \
    mkdir -p /opt/hayabusa-src/bin; \
    if [ "$TARGETARCH" = arm64 ]; then \
        cargo install -q --locked --root /opt/hayabusa-src \
            --git https://github.com/Yamato-Security/hayabusa.git --tag v2.19.0 hayabusa; \
        /opt/hayabusa-src/bin/hayabusa help | grep -q 'Hayabusa v2\.19\.0'; \
    fi

# mac_apt (mac_triage runs `mac_apt.py ... MOUNTED <path> <module>`), master
# as of the analysed commit's day (7e77891, 2026-07-03), with its
# requirements.txt resolved as published that day (none but three are pinned).
RUN set -eux; \
    git init -q /opt/mac_apt; \
    git -C /opt/mac_apt remote add origin https://github.com/ydkhatri/mac_apt.git; \
    git -C /opt/mac_apt fetch -q --depth 1 origin 7e77891122cf55ee5a1876ca22e162a4f33d5a15; \
    git -C /opt/mac_apt checkout -q --detach FETCH_HEAD; \
    rm -rf /opt/mac_apt/.git; \
    uv venv -q /opt/mac_apt/.venv --python /usr/bin/python3.12; \
    cd /opt/mac_apt; \
    # Its last line is the bundled pyaff4 zip by file name, which pip accepts
    # but uv does not (the name it reads from the file name is not the
    # package's); the same zip is named as pyaff4 for uv.
    sed 's|^other_dependencies/\(pyaff4-.*\.zip\)$|pyaff4 @ file:///opt/mac_apt/other_dependencies/\1|' requirements.txt > /tmp/mac_apt-req.txt; \
    grep -q '^pyaff4 @ ' /tmp/mac_apt-req.txt; \
    uv pip install -q --no-cache --python /opt/mac_apt/.venv/bin/python --exclude-newer 2026-07-10 -r /tmp/mac_apt-req.txt; \
    # Its statx syscall table names 64-bit Arm "arm64" (291), as the kernel
    # does, but Python on Linux reports "aarch64", so mac_apt fails to import
    # there; the same number is added under that name. x86_64 is unchanged.
    sed -i 's|^    "arm64": 291,$|&\n    "aarch64": 291,|' plugins/helpers/statx.py; \
    grep -q '"aarch64": 291' plugins/helpers/statx.py; \
    /opt/mac_apt/.venv/bin/python mac_apt.py -h >/dev/null

# ---------------------------------------------------------------------------
# Runtime image.
# ---------------------------------------------------------------------------
FROM ${BASE_IMAGE}

ARG TARGETARCH

# Tools findevil-mcp runs that the base image lacks, from Ubuntu 22.04:
# ausearch (auditd), pffexport (pff-tools, pst_parse), esedbexport
# (libesedb-utils, srum_parse), and sudo, which disk_mount runs ewfmount,
# mount, umount and mmls with (`sudo -n`). docker/dfir.Dockerfile gives its
# user passwordless sudo, as the SIFT VM does; so does this image, for every
# user. unzip unpacks the downloads below.
RUN mkdir -p /tmp/apt-parts && cp /etc/apt/sources.list.d/*.list /tmp/apt-parts/ \
    && rm -f /tmp/apt-parts/zeek.list \
    && apt-get -o Dir::Etc::SourceParts=/tmp/apt-parts update -qq \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Dir::Etc::SourceParts=/tmp/apt-parts install -y -qq --no-install-recommends \
        auditd pff-tools libesedb-utils sudo unzip >/dev/null \
    && rm -rf /var/lib/apt/lists/* /tmp/apt-parts \
    && echo 'ALL ALL=(ALL:ALL) NOPASSWD: ALL' > /etc/sudoers.d/verdict-dfir \
    && chmod 440 /etc/sudoers.d/verdict-dfir

# Volatility 3 2.27.0, the version requirements.txt and docker/dfir.Dockerfile
# pin (SIFT Workstation 2026.03.24 parity; the base image has 2.28.2), in its
# own environment with its dependencies as published on the analysed commit's
# day. Its symbol folders are left writable, as in docker/dfir.Dockerfile:
# vol caches the Windows symbols it downloads there.
RUN set -eux; \
    uv venv -q /opt/volatility3-2.27.0 --python /usr/bin/python3.12; \
    uv pip install -q --no-cache --python /opt/volatility3-2.27.0/bin/python --exclude-newer 2026-07-10 'volatility3==2.27.0'; \
    d=$(/opt/volatility3-2.27.0/bin/python -c 'import os, volatility3; print(os.path.dirname(volatility3.__file__))'); \
    mkdir -p "$d/symbols" "$d/framework/symbols"; \
    chmod -R a+rwX "$d/symbols" "$d/framework/symbols"; \
    /opt/volatility3-2.27.0/bin/vol --help >/dev/null

# Hayabusa 2.19.0 (docker/dfir.Dockerfile's pin; hayabusa_scan passes the 2.x
# flag --no-wizard) for this platform, and its rules. On 64-bit Arm the
# release zip's binary is replaced with the one built above. The rules are what
# `hayabusa update-rules -r /opt/hayabusa-mcp/rules` fetches: the
# hayabusa-rules repository, here at its last commit before the analysed
# commit (619d444, 2026-07-06) so every build has the same rules.
COPY --from=build /opt/hayabusa-src/bin/ /tmp/hayabusa-src/bin/
RUN set -eux; \
    case "$TARGETARCH" in \
        arm64) h=hayabusa-2.19.0-lin-aarch64-gnu ;; \
        amd64) h=hayabusa-2.19.0-lin-x64-gnu ;; \
        *) echo "unsupported arch $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/hayabusa.zip "https://github.com/Yamato-Security/hayabusa/releases/download/v2.19.0/$h.zip"; \
    mkdir -p /opt/hayabusa-2.19.0; unzip -q /tmp/hayabusa.zip -d /opt/hayabusa-2.19.0; rm /tmp/hayabusa.zip; \
    if [ "$TARGETARCH" = arm64 ]; then cp /tmp/hayabusa-src/bin/hayabusa "/opt/hayabusa-2.19.0/$h"; fi; rm -rf /tmp/hayabusa-src; \
    chmod 755 "/opt/hayabusa-2.19.0/$h"; ln -s "/opt/hayabusa-2.19.0/$h" /opt/hayabusa-2.19.0/hayabusa; \
    /opt/hayabusa-2.19.0/hayabusa help > /tmp/hayabusa-help; grep -q 'Hayabusa v2\.19\.0' /tmp/hayabusa-help; rm /tmp/hayabusa-help; \
    git init -q /opt/hayabusa-mcp/rules; \
    git -C /opt/hayabusa-mcp/rules remote add origin https://github.com/Yamato-Security/hayabusa-rules.git; \
    git -C /opt/hayabusa-mcp/rules fetch -q --depth 1 origin 619d444326c614d72170516fb1638ce5bb003d51; \
    git -C /opt/hayabusa-mcp/rules checkout -q --detach FETCH_HEAD; \
    rm -rf /opt/hayabusa-mcp/rules/.git; \
    test -d /opt/hayabusa-mcp/rules/config

# Velociraptor 0.74.6 (docker/dfir.Dockerfile's pin) for this platform.
RUN set -eux; \
    case "$TARGETARCH" in arm64) a=linux-arm64 ;; amd64) a=linux-amd64-musl ;; esac; \
    curl -fsSL -o /usr/local/bin/velociraptor "https://github.com/Velocidex/velociraptor/releases/download/v0.74/velociraptor-v0.74.6-$a"; \
    chmod 755 /usr/local/bin/velociraptor; \
    velociraptor version | head -3

# INDXParse (indx_parse runs INDXParse.py): docker/dfir.Dockerfile installs it
# from its repository's default branch, whose last commit is 038e8ec
# (2023-11-01); its one dependency, jinja2, as published on the analysed
# commit's day.
RUN set -eux; \
    uv venv -q /opt/indxparse --python /usr/bin/python3.12; \
    uv pip install -q --no-cache --python /opt/indxparse/bin/python --exclude-newer 2026-07-10 \
        'indxparse @ git+https://github.com/williballenthin/INDXParse.git@038e8ec836cf23600124db74b40757b7184c08c5'; \
    ln -s /opt/indxparse/bin/INDXParse.py /usr/local/bin/INDXParse.py; \
    INDXParse.py -h >/dev/null

# Eric Zimmerman's tools as ez_parse runs them: $EZTOOLS_DIR/<Tool>, a
# command, as docker/dfir.Dockerfile's wrappers make them. Six of its seven
# are the base image's .NET 10 builds; WxTCmd, which it lacks, is the
# current build from Eric Zimmerman's site (the download is not versioned,
# so it is not pinned).
RUN set -eux; \
    mkdir -p /opt/eztools /opt/eztools-dl; \
    curl -fsSL -o /tmp/WxTCmd.zip https://download.ericzimmermanstools.com/net/WxTCmd.zip; \
    unzip -q /tmp/WxTCmd.zip -d /opt/eztools-dl/WxTCmd; rm /tmp/WxTCmd.zip; \
    for t in LECmd JLECmd AmcacheParser AppCompatCacheParser RBCmd SBECmd WxTCmd; do \
        dll=/opt/zimmermantools/$t.dll; [ -f "$dll" ] || dll=/opt/eztools-dl/$t/$t.dll; test -f "$dll"; \
        printf '#!/bin/sh\nexec /usr/local/share/dotnet/dotnet %s "$@"\n' "$dll" > "/opt/eztools/$t"; \
        chmod 755 "/opt/eztools/$t"; \
    done; \
    /opt/eztools/WxTCmd --help >/dev/null 2>&1 || DOTNET_ROLL_FORWARD=Major /opt/eztools/WxTCmd --help >/dev/null

# Plaso under the names plaso_parse looks for (log2timeline.py, psort.py);
# the base image installs it as log2timeline and psort.
RUN ln -s /usr/local/bin/log2timeline /usr/local/bin/log2timeline.py \
    && ln -s /usr/local/bin/psort /usr/local/bin/psort.py \
    && printf '#!/bin/sh\nexec /opt/mac_apt/.venv/bin/python /opt/mac_apt/mac_apt.py "$@"\n' > /usr/local/bin/mac_apt.py \
    && chmod 755 /usr/local/bin/mac_apt.py

COPY --from=build /opt/mac_apt /opt/mac_apt

# The source tree with the built binary (scripts/run-mcp-rust.sh runs
# target/release/findevil-mcp when it is there, else `cargo run`), also at
# /usr/local/bin/findevil-mcp, where the root Dockerfile puts it and
# findevil_agent's MCP client looks for it. Cargo's target folder is
# otherwise dropped.
COPY --from=build /opt/verdict-dfir /opt/verdict-dfir
RUN set -eux; \
    cd /opt/verdict-dfir; \
    cp target/release/findevil-mcp /tmp/findevil-mcp; rm -rf target; \
    mkdir -p target/release; mv /tmp/findevil-mcp target/release/findevil-mcp; \
    ln -s /opt/verdict-dfir/target/release/findevil-mcp /usr/local/bin/findevil-mcp; \
    # findevil-agent-mcp: uv's environment in services/agent_mcp from its
    # uv.lock (--frozen), without the dev extra, on the base image's Python
    # 3.12 (pyproject: >=3.11,<3.13; the repository's images use 3.11, which
    # the base image does not have). findevil-agent is its editable path
    # dependency, as uv.lock records it.
    cd services/agent_mcp; \
    UV_PYTHON_DOWNLOADS=never uv sync -q --frozen --no-dev --no-cache --python /usr/bin/python3.12; \
    .venv/bin/python -c 'import findevil_agent_mcp.server, findevil_agent'

COPY servers/verdict-dfir/mux.py /opt/verdict-bench/mux.py

# Where findevil-mcp finds its tools, as docker/dfir.Dockerfile sets it, with
# this image's paths. FINDEVIL_HOME (the case store) and PROJECT_LOCAL (the
# runtime state scripts/lib/project-env.sh keeps in the repository) are set
# per run by the bench, since /opt/verdict-dfir is not writable.
ENV HAYABUSA_BIN=/opt/hayabusa-2.19.0/hayabusa \
    HAYABUSA_RULES_BASE=/opt/hayabusa-mcp \
    VELOCIRAPTOR_BIN=/usr/local/bin/velociraptor \
    TSHARK_BIN=/usr/bin/tshark \
    SURICATA_BIN=/usr/bin/suricata \
    NFDUMP_BIN=/usr/local/bin/nfdump \
    AUSEARCH_BIN=/sbin/ausearch \
    VOLATILITY_BIN=/opt/volatility3-2.27.0/bin/vol \
    EZTOOLS_DIR=/opt/eztools \
    FINDEVIL_FLS_BIN=/usr/bin/fls \
    FINDEVIL_ICAT_BIN=/usr/bin/icat \
    EWF_MOUNT_BIN=/usr/local/bin/ewfmount \
    FINDEVIL_MOUNT_BIN=/usr/bin/mount \
    FINDEVIL_UMOUNT_BIN=/usr/bin/umount \
    DOTNET_ROLL_FORWARD=Major

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation
