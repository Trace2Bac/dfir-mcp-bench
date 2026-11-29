# One winforensics-mcp variant: winforensics-mcp's source at REF with the
# listed patches, installed with every optional extra (remote, yara,
# virustotal, pcap) in its own virtualenv from its uv.lock, on top of
# BASE_IMAGE. The lock file pins every package, so no constraints file is
# needed; `uv sync --locked` refuses to build if the lock and pyproject.toml
# disagree. Some locked libyal bindings (libscca-python, ...) have no Linux
# wheel for this Python and arch and are compiled from their sdists, so gcc,
# make, pkg-config and the Python headers are installed for that step only.
#
# winforensics-mcp publishes no image. BASE_IMAGE is mulder's release image,
# used for what every claude-code run shares (the Claude Code binary bundled
# with its Claude Agent SDK, Python 3.12, uv and the entrypoint that runs as
# the mulder user). mulder itself is not used.
#
# The server parses artifacts with Python libraries, and runs two programs:
# - sidr (windows_search_parse), the Rust binary the repository ships in
#   .tools/ (sidr for arm64, sidr_x86 for amd64, both v0.9.2 at commit
#   c7d3744). It is found as $WINFORENSICS_SIDR_PATH, then
#   <repo>/.tools/<binary>, then sidr on PATH, so the source tree stays where
#   it was checked out (installed editable, as uv sync does).
# - diec, Detect It Easy's console program (die_analyze_file,
#   die_scan_directory), found on PATH, then in fixed folders. On amd64 it is
#   taken from DIE's own Ubuntu 22.04 package; DIE publishes no Linux arm64
#   build, so on arm64 diec is built here from DIE-engine's source.
#
# Not installable: the remote targets of remote_collect_artifacts and
# remote_get_system_info (a Windows host reached over WinRM, SSH or SMB),
# and VirusTotal (the vt_* tools need its API and a key). Their Python
# clients (pywinrm, paramiko, smbprotocol, vt-py) are installed.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/winforensics-mcp/variants/<variant>.env.

ARG BASE_IMAGE
ARG TARGETARCH

# diec from DIE-engine 3.21, the release current on the analysed commit's day
# (cce7f36, 2026-09-29). Each stage below leaves the same layout in /out:
# usr/bin/diec and its databases (db, db_custom, info, yara_rules) under
# usr/lib/die. The package's diec links the same Qt libraries (QtCore,
# QtScript) as the source build, and its four databases are identical to
# those of commit 72947a0.

# amd64: diec and its databases from DIE's release package for Ubuntu 22.04
# (die_3.21_Ubuntu_22.04_amd64.deb, checked by its sha256); the GUI programs
# (die, diel) in it are left out.
FROM ${BASE_IMAGE} AS diec-amd64
RUN set -eux; \
    curl -fsSL -o /tmp/die.deb \
        https://github.com/horsicq/DIE-engine/releases/download/3.21/die_3.21_Ubuntu_22.04_amd64.deb; \
    echo "c59e2fcab4203eac44fc172a2209ebb209b27c4d2e883f9830ac42583f186007  /tmp/die.deb" | sha256sum -c -; \
    dpkg-deb -x /tmp/die.deb /tmp/die; \
    mkdir -p /out/usr/bin /out/usr/lib/die; \
    cp /tmp/die/usr/bin/diec /out/usr/bin/; \
    cp -r /tmp/die/usr/lib/die/db /tmp/die/usr/lib/die/db_custom /tmp/die/usr/lib/die/info \
        /tmp/die/usr/lib/die/yara_rules /out/usr/lib/die/; \
    rm -rf /tmp/die /tmp/die.deb

# arm64: built from DIE-engine 3.21 (commit 72947a0), its console_source only
# (no GUI). Built in its own stage on the base image (Ubuntu 22.04) so that
# the compiler and Qt headers stay out of the final image.
FROM ${BASE_IMAGE} AS diec-arm64
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        build-essential qtbase5-dev qtscript5-dev qttools5-dev-tools libqt5svg5-dev >/dev/null
RUN set -eux; \
    git clone -q --depth 1 --branch 3.21 --recurse-submodules --shallow-submodules \
        https://github.com/horsicq/DIE-engine.git /die; \
    test "$(git -C /die rev-parse HEAD)" = 72947a0c71dc741165411d63c01bfca79809513e; \
    cd /die; cp -f build_tools/build.pri .; \
    (cd build_libs && qmake build_libs.pro && make -s -j"$(nproc)" >/tmp/libs.log 2>&1) \
        || { tail -40 /tmp/libs.log; exit 1; }; \
    (cd console_source && qmake console_source.pro "DEFINES+=QT_NO_DEBUG_OUTPUT" \
        && make -s -j"$(nproc)" >/tmp/diec.log 2>&1) || { tail -40 /tmp/diec.log; exit 1; }; \
    strip build/release/diec; \
    mkdir -p /out/usr/bin /out/usr/lib/die; \
    cp build/release/diec /out/usr/bin/; \
    cp -r Detect-It-Easy/db Detect-It-Easy/db_custom XInfoDB/info XYara/yara_rules /out/usr/lib/die/

FROM diec-${TARGETARCH} AS diec

FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/x746b/winforensics-mcp.git

# diec where DIE's own Ubuntu package puts it (/usr/bin/diec, with its
# signature database under /usr/lib/die), and the Qt libraries it links.
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        libqt5core5a libqt5script5 >/dev/null \
    && rm -rf /var/lib/apt/lists/*
COPY --from=diec /out/ /
RUN diec --version && diec -j /bin/ls | grep -q '"detects"'

COPY servers/winforensics-mcp/patches/ /tmp/bench-patches/

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/winforensics-mcp; \
    mv /tmp/src /opt/winforensics-mcp; \
    cd /opt/winforensics-mcp; \
    apt-get update -qq; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        gcc libc6-dev make pkg-config python3.12-dev >/dev/null; \
    UV_PROJECT_ENVIRONMENT=/opt/winforensics-mcp/.venv uv sync -q --locked --no-cache \
        --python python3 --extra all; \
    DEBIAN_FRONTEND=noninteractive apt-get purge -y -qq --auto-remove gcc libc6-dev make pkg-config python3.12-dev >/dev/null; \
    rm -rf /var/lib/apt/lists/*; \
    .venv/bin/python -c 'import pyscca, pyesedb, pyfwsi, yara, scapy, vt, winrm, paramiko, smbclient'; \
    for b in sidr sidr_x86; do test -x ".tools/$b"; done; \
    case "$(uname -m)" in aarch64) b=sidr ;; *) b=sidr_x86 ;; esac; \
    ".tools/$b" --version

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
WORKDIR /mulder-investigation
