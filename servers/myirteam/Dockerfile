# One MyIRTeam variant: MyIRTeam's source at REF with the listed patches, its
# four MCP servers (myirteam-core, local-forensic, ir-collect,
# artifact-forensic) run with one virtualenv that has mcp at the versions in
# constraints.txt (each requirements.txt says only mcp>=1.27,<2), on top of
# BASE_IMAGE. servers/myirteam/mux.py serves the four to the bench as one
# stdio server, starting each as mcp-config.example.json does
# (python portable_mcp.py <server>, from the repository root).
#
# MyIRTeam is written for Windows. Its servers run the external programs it
# lists in External Tools/external_tools_manifest.json, which the repository
# leaves out ("Obtain tools separately"), from fixed paths under
# External Tools/ (Windows .exe files whose SHA-256 is pinned in the code),
# or from the path in <TOOL>_EXE with the hash in <TOOL>_EXPECTED_SHA256.
# The image gives the Linux build of each tool that has one, at the version
# the manifest names, and /opt/myirteam-bench/tools.env sets the two
# variables for each (the hash is the installed file's, taken at build):
# - Hayabusa 3.10.0, the EVTX analyzer (HAYABUSA_EXE): the rules and config
#   of the lin-*-gnu release. The gnu release binary needs glibc 2.38 and
#   the base image (Ubuntu 22.04) has 2.35, so on x86-64 the binary is the
#   release's static lin-x64-musl build, and on 64-bit Arm, which has no
#   musl build, it is built from the v3.10.0 tag (cargo build --release
#   --locked, Rust 1.95.0, its rust-version) on the base image.
# - YARA-X 1.19.0 (yr, the release binary), the primary YARA backend
#   (YARAX_EXE), and classic YARA (/usr/bin/yara, 4.1.3 from Ubuntu 22.04 in
#   the base image), the fallback (YARA_EXE); the manifest gives no version
#   for classic YARA.
# - capa 7.1.0, from its source tag with its rules and sigs (the release's
#   standalone binary is x86_64 only), in its own virtualenv at the versions
#   in its requirements.txt (CAPA_EXE). That virtualenv is Python 3.11 (uv's
#   managed build): its pinned python-flirt 0.8.6 has no wheel for 3.12.
# - EvtxECmd, PECmd, AmcacheParser, RECmd and MFTECmd: the base image's .NET
#   builds (/opt/zimmermantools, run with dotnet), each behind a script that
#   runs its assembly (<TOOL>_EXE). Their version is the base image's, not
#   the manifest's 2026.5.0. RECmd's batch profiles are read from the fixed
#   External Tools/EZTools/RECmd/BatchExamples with pinned hashes; the base
#   image's copies have those hashes and are copied there.
# Not installed, so the tools that need them fail on Linux:
# - IR_Collect.exe (9-Security/IR_Collect, a .NET Framework 4 WinForms
#   program built with Windows' csc.exe), which every ir-collect tool but
#   get_ircollect_info runs.
# - PowerShell, Sysinternals (autorunsc, sigcheck, handle) and the live
#   Windows host that every local-forensic tool reads.
# - KAPE, WinPmem (listed in the manifest, run by no tool).
#
# MyIRTeam publishes no image. BASE_IMAGE is mulder's release image, used for
# what every claude-code run shares (the Claude Code binary bundled with its
# Claude Agent SDK, Python 3.12, uv and the entrypoint that runs as the mulder
# user) and for YARA and the EZ Tools. mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/myirteam/variants/<variant>.env.

ARG BASE_IMAGE

# Hayabusa 3.10.0's binary: the release's musl build on x86-64, else built
# against the base image's glibc.
FROM ${BASE_IMAGE} AS hayabusa-build
ARG TARGETARCH
RUN set -eux; \
    if [ "$TARGETARCH" = amd64 ]; then \
        curl -fsSL -o /tmp/hayabusa.zip https://github.com/Yamato-Security/hayabusa/releases/download/v3.10.0/hayabusa-3.10.0-lin-x64-musl.zip; \
        echo "9f2f2415c74e4dd8ddb0f0fd1fc240921cc0a91a5c07e66a4a75fe652a592861  /tmp/hayabusa.zip" | sha256sum -c -; \
        python3 -c 'import sys, zipfile; open(sys.argv[2], "wb").write(zipfile.ZipFile(sys.argv[1]).read("hayabusa-3.10.0-lin-x64-musl"))' /tmp/hayabusa.zip /tmp/hayabusa-bin; \
        chmod 755 /tmp/hayabusa-bin; rm /tmp/hayabusa.zip; \
        /tmp/hayabusa-bin help >/dev/null; \
        exit 0; \
    fi; \
    apt-get update -qq; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        gcc g++ libc6-dev make perl pkg-config cmake >/dev/null; \
    curl -fsSL https://sh.rustup.rs | sh -s -- -y -q --profile minimal --default-toolchain 1.95.0; \
    git clone -q --depth 1 --branch v3.10.0 https://github.com/Yamato-Security/hayabusa.git /tmp/hayabusa; \
    cd /tmp/hayabusa; \
    "$HOME/.cargo/bin/cargo" build -q --release --locked; \
    cp target/release/hayabusa /tmp/hayabusa-bin; \
    /tmp/hayabusa-bin help >/dev/null

FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/9-Security/MyIRTeam.git
ARG TARGETARCH

# Hayabusa 3.10.0 (rules and config) and YARA-X 1.19.0, the versions the
# manifest names, from their GitHub releases (hashes as the releases list
# them); Hayabusa's gnu release binary is replaced by the one from the stage
# above.
RUN set -eux; \
    case "$TARGETARCH" in \
        arm64) h=lin-aarch64-gnu; hsum=726623a238549c3274ae998ec11de7b205f728ebd592a776cd6eb8d82a3746ad; \
               y=aarch64-unknown-linux-gnu; ysum=20443fc16081c68f7a2ca070feb84ae33a89c7dc726851bf050690e55937db77 ;; \
        amd64) h=lin-x64-gnu; hsum=5879131758c142b0d30d14e4b3f4019155507384d22ad1ce55868670325a071c; \
               y=x86_64-unknown-linux-gnu; ysum=a97d78189e3548797ac45b7b4a5fd8975783861875c594f772ec9b8bb5fa4d72 ;; \
        *) echo "unsupported arch $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/hayabusa.zip "https://github.com/Yamato-Security/hayabusa/releases/download/v3.10.0/hayabusa-3.10.0-$h.zip"; \
    echo "$hsum  /tmp/hayabusa.zip" | sha256sum -c -; \
    mkdir -p /opt/myirteam-tools/hayabusa; \
    python3 -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' /tmp/hayabusa.zip /opt/myirteam-tools/hayabusa; \
    rm "/opt/myirteam-tools/hayabusa/hayabusa-3.10.0-$h"; \
    rm /tmp/hayabusa.zip; \
    curl -fsSL -o /tmp/yara-x.tar.gz "https://github.com/VirusTotal/yara-x/releases/download/v1.19.0/yara-x-v1.19.0-$y.tar.gz"; \
    echo "$ysum  /tmp/yara-x.tar.gz" | sha256sum -c -; \
    mkdir -p /opt/myirteam-tools/yara-x; \
    tar -xzf /tmp/yara-x.tar.gz -C /opt/myirteam-tools/yara-x; \
    rm /tmp/yara-x.tar.gz; \
    /opt/myirteam-tools/yara-x/yr --version
COPY --from=hayabusa-build /tmp/hayabusa-bin /opt/myirteam-tools/hayabusa/hayabusa
RUN /opt/myirteam-tools/hayabusa/hayabusa help >/dev/null

# capa 7.1.0 from its source tag, with its rules submodule and sigs, installed
# editable so that it finds them where a source checkout keeps them. Python
# 3.11 is put under /opt so that every user can run it.
RUN set -eux; \
    export UV_PYTHON_INSTALL_DIR=/opt/myirteam-tools/python; \
    git clone -q --depth 1 --branch v7.1.0 https://github.com/mandiant/capa.git /opt/myirteam-tools/capa; \
    git -C /opt/myirteam-tools/capa submodule update -q --init --depth 1 rules; \
    uv venv -q /opt/myirteam-tools/capa/.venv --managed-python --python 3.11; \
    grep -v '^pip==\|^setuptools==' /opt/myirteam-tools/capa/requirements.txt > /tmp/capa-constraints.txt; \
    uv pip install -q --no-cache --python /opt/myirteam-tools/capa/.venv/bin/python \
        -c /tmp/capa-constraints.txt -e /opt/myirteam-tools/capa; \
    /opt/myirteam-tools/capa/.venv/bin/capa --version

# The EZ Tools as scripts that run the base image's assemblies.
RUN set -eux; \
    for t in EvtxeCmd/EvtxECmd PECmd AmcacheParser RECmd/RECmd MFTECmd; do \
        n=${t##*/}; dll=/opt/zimmermantools/$t.dll; test -f "$dll"; \
        mkdir -p "/opt/myirteam-tools/eztools/$n"; \
        printf '#!/bin/sh\nexec dotnet %s "$@"\n' "$dll" > "/opt/myirteam-tools/eztools/$n/$n"; \
        chmod 755 "/opt/myirteam-tools/eztools/$n/$n"; \
    done

COPY servers/myirteam/patches/ /tmp/bench-patches/
COPY servers/myirteam/constraints.txt /tmp/myirteam-constraints.txt
COPY servers/myirteam/mux.py /opt/myirteam-bench/mux.py

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/myirteam; \
    mv /tmp/src /opt/myirteam; \
    mkdir -p "/opt/myirteam/External Tools/EZTools/RECmd"; \
    cp -r /opt/zimmermantools/RECmd/BatchExamples "/opt/myirteam/External Tools/EZTools/RECmd/BatchExamples"; \
    uv venv -q /opt/myirteam/.venv --python python3.12; \
    uv pip install -q --no-cache --python /opt/myirteam/.venv/bin/python \
        -c /tmp/myirteam-constraints.txt \
        -r /opt/myirteam/core-mcp/requirements.txt -r /opt/myirteam/mcp-server/requirements.txt \
        -r /opt/myirteam/ir-collect-mcp/requirements.txt -r /opt/myirteam/artifact-forensic-mcp/requirements.txt; \
    /opt/myirteam/.venv/bin/python -c 'import mcp.server.fastmcp'; \
    { \
        echo '# Where MyIRTeam finds its external tools in this image (see the Dockerfile);'; \
        echo '# a variable set beforehand (by a PoC) is kept.'; \
        echo 'export PYTHONUTF8=1 PYTHONUNBUFFERED=1'; \
        put() { echo "export $1_EXE=\"\${$1_EXE-$2}\" $1_EXPECTED_SHA256=\"\${$1_EXPECTED_SHA256-$(sha256sum "$2" | cut -d' ' -f1)}\""; }; \
        put HAYABUSA /opt/myirteam-tools/hayabusa/hayabusa; \
        put YARAX /opt/myirteam-tools/yara-x/yr; \
        put YARA /usr/bin/yara; \
        put CAPA /opt/myirteam-tools/capa/.venv/bin/capa; \
        put EVTXECMD /opt/myirteam-tools/eztools/EvtxECmd/EvtxECmd; \
        put PECMD /opt/myirteam-tools/eztools/PECmd/PECmd; \
        put AMCACHEPARSER /opt/myirteam-tools/eztools/AmcacheParser/AmcacheParser; \
        put RECMD /opt/myirteam-tools/eztools/RECmd/RECmd; \
        put MFTECMD /opt/myirteam-tools/eztools/MFTECmd/MFTECmd; \
    } > /opt/myirteam-bench/tools.env; \
    cat /opt/myirteam-bench/tools.env

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation
