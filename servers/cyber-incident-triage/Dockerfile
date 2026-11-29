# One cyber-incident-triage variant: Cyber-Incident-Investigation-and-Triage-
# MCP-Server's source at REF with the listed patches, installed in its own
# virtualenv (requirements.txt plus the Python packages its install.ps1 adds,
# at the versions in constraints.txt, since it pins none) on top of
# BASE_IMAGE. The bench calls it cyber-incident-triage: Docker image names
# must be lowercase, and Claude Code's mcp__<server>__<tool> names must stay
# within 64 characters.
#
# The server publishes no image and is written for Windows (install.ps1, a
# D:\forensics_mcp_server layout of bundled tools under Tools\). BASE_IMAGE is
# mulder's release image, used for what every claude-code run shares (the
# Claude Code binary bundled with its Claude Agent SDK, Python 3.12, uv and
# the entrypoint) and for the Linux builds of the tools the server runs:
# The Sleuth Kit (mmls, fls, icat, ...) and Eric Zimmerman's tools under
# /opt/zimmermantools with the .NET runtime. mulder itself is not used.
#
# What runs on Linux and what does not (no change to the server's code):
# - The server's own Windows code paths are not taken: Arsenal Image Mounter
#   is used only when platform.system() is Windows, so prepare_disk_image
#   takes its SleuthKit path, as the server does on other hosts.
# - KAPE (kape.exe) is Windows-only and not installed: the tools that run it
#   (analyze_registry, analyze_prefetch, analyze_shellbags, analyze_lnk_files,
#   analyze_jump_lists, kape_parse_artifact, get_kape_modules_catalog) report
#   it missing.
# - WSL (wsl.exe) does not exist on Linux: the LVM and APFS mounters and
#   browse_wsl_path, which run their commands through it, fail (the
#   wsl-stub variant below adds a stand-in).
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/cyber-incident-triage/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE} AS cirt

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/abhiii011/Cyber-Incident-Investigation-and-Triage-MCP-Server.git

# crack_hash runs Hashcat, which the server looks up on PATH when its
# configured hashcat.exe is missing (app_config._resolve_hashcat). Ubuntu
# 22.04's hashcat (6.2.5; the config names 6.2.6) with POCL, an OpenCL
# runtime for the CPU, since the container has no GPU, and the OpenCL loader
# hashcat opens it through (without it hashcat finds no OpenCL, or crashes).
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        hashcat pocl-opencl-icd ocl-icd-libopencl1 libnss-wrapper >/dev/null \
    && rm -rf /var/lib/apt/lists/*

# hashcat 6.2.5 finds its profile folder with getpwuid() and crashes when the
# user has no passwd entry, as the host user the bench runs PoCs as has none
# in the image. This hashcat, first on PATH (the server takes the one
# shutil.which finds), gives that user an entry through nss_wrapper and runs
# /usr/bin/hashcat; for a user with an entry it runs it as it is.
RUN printf '%s\n' '#!/bin/sh' \
        'if ! getent passwd "$(id -u)" >/dev/null; then' \
        '    f="${TMPDIR:-/tmp}/bench-passwd-$(id -u)"' \
        '    { cat /etc/passwd; echo "bench:x:$(id -u):$(id -g)::${HOME:-/tmp}:/bin/sh"; } > "$f"' \
        '    export LD_PRELOAD=libnss_wrapper.so NSS_WRAPPER_PASSWD="$f" NSS_WRAPPER_GROUP=/etc/group' \
        'fi' \
        'exec /usr/bin/hashcat "$@"' > /usr/local/bin/hashcat \
    && chmod 755 /usr/local/bin/hashcat

COPY servers/cyber-incident-triage/patches/ /tmp/bench-patches/
COPY servers/cyber-incident-triage/constraints.txt /tmp/cirt-constraints.txt

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/cyber-incident-triage; \
    mv /tmp/src /opt/cyber-incident-triage

WORKDIR /opt/cyber-incident-triage

# The deployment config.yaml on Linux: its paths are Windows paths under
# D:\forensics_mcp_server, which the server re-roots to its own folder
# (app_config._remap_config_paths) but keeps with backslashes, one file name
# on Linux. Only the separators change; every value stays as shipped.
RUN set -eux; \
    sed -i 's#\\\\#/#g' config/config.yaml; \
    ! grep -n '\\' config/config.yaml

# The tools the config expects under Tools/ (install.ps1 has the user put
# them there), from their Linux builds and at the paths the config names:
# - SleuthKit: the config's .exe paths, linked to the image's binaries.
# - EZ Tools the server runs directly from KAPE's Modules/bin (MFTECmd,
#   AppCompatCacheParser, AmcacheParser, EvtxECmd/EvtxECmd): the image has
#   them as .NET assemblies run with dotnet, so each .exe is a script that
#   runs its assembly.
# - Volatility 3: install.ps1 installs its bundled Tools/volatility3 editable
#   and the config runs tools/volatility3/vol.py (lower-case tools, a
#   separate folder on Linux). The source of v2.28.0, the release current on
#   the analysed commit's day (the image's own vol is 2.28.2).
# - UnifiedLogReader, imported from Tools/macos_forensics/UnifiedLogReader,
#   at its last commit (39f774e, 2025-07-25).
RUN set -eux; \
    tsk=Tools/sleuthkit-4.14.0-win32/bin; mkdir -p "$tsk"; \
    for t in mmls fsstat fls icat ifind istat blkls img_stat; do \
        test -x "/usr/bin/$t"; ln -s "/usr/bin/$t" "$tsk/$t.exe"; \
    done; \
    bin=Tools/kape_binaries/Modules/bin; mkdir -p "$bin/EvtxECmd"; \
    for t in MFTECmd AppCompatCacheParser AmcacheParser EvtxECmd/EvtxECmd; do \
        case $t in EvtxECmd/*) dll=/opt/zimmermantools/EvtxeCmd/EvtxECmd.dll ;; *) dll=/opt/zimmermantools/$t.dll ;; esac; \
        test -f "$dll"; \
        printf '#!/bin/sh\nexec dotnet %s "$@"\n' "$dll" > "$bin/$t.exe"; \
        chmod 755 "$bin/$t.exe"; \
    done; \
    git clone -q --depth 1 --branch v2.28.0 https://github.com/volatilityfoundation/volatility3.git tools/volatility3; \
    test "$(git -C tools/volatility3 rev-parse HEAD)" = d61335e2a54961bfd619fe6cd7f7b27f01481604; \
    git init -q Tools/macos_forensics/UnifiedLogReader; \
    git -C Tools/macos_forensics/UnifiedLogReader fetch -q --depth 1 \
        https://github.com/ydkhatri/UnifiedLogReader.git 39f774e41be45a780f84e1486ce49b2ed31cab9f; \
    git -C Tools/macos_forensics/UnifiedLogReader checkout -q --detach FETCH_HEAD

RUN set -eux; \
    uv venv -q .venv --python python3; \
    uv pip install -q --no-cache --python .venv/bin/python \
        -c /tmp/cirt-constraints.txt --build-constraint /tmp/cirt-constraints.txt \
        -r requirements.txt -e tools/volatility3 \
        'chainbreaker @ git+https://github.com/n0fate/chainbreaker.git@2eb467d9355e61f1dfecee1cec41b06033186326'

# list_memory_plugins runs "python.exe vol.py --help" by name. On Windows
# that finds the server's own venv\Scripts\python.exe (CreateProcess looks
# in the running program's folder first); this python.exe on PATH runs the
# server's venv Python the same way.
RUN printf '#!/bin/sh\nexec /opt/cyber-incident-triage/.venv/bin/python "$@"\n' > /usr/local/bin/python.exe \
    && chmod 755 /usr/local/bin/python.exe

# The server writes its output (forensic_output: cases, logs, extractions),
# temp folder and stderr.log inside its own folder. Each is a link into
# /tmp/cirt-db, which the server command points at the run's ${DB_DIR}, so a
# run's files land there and any user can write them.
RUN set -eux; \
    ln -s /tmp/cirt-db/forensic_output forensic_output; \
    ln -s /tmp/cirt-db/temp temp; \
    ln -s /tmp/cirt-db/stderr.log stderr.log

COPY servers/cyber-incident-triage/launch.py /opt/cirt-bench/launch.py

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation

# TARGET=kape-stub (variant cyber-incident-triage-39e8509-kape-stub): the
# server as above with a Linux stand-in for kape.exe at the path its config
# names (Tools/kape_binaries/kape.exe). KAPE is a Windows-only binary that
# the bench cannot ship or run; the stand-in (kape-stub/kape.exe, a Python
# script run with the server's virtualenv and its python-registry) imitates
# KAPE running RECmd's batch mode, which is what the server's registry and
# kape_parse_artifact paths depend on (see its docstring). No server code
# changes.
FROM cirt AS kape-stub
COPY --chmod=755 servers/cyber-incident-triage/kape-stub/kape.exe /opt/cyber-incident-triage/Tools/kape_binaries/kape.exe

# TARGET=wsl-stub (variant cyber-incident-triage-39e8509-wsl-stub): the
# server as above with a Linux stand-in for wsl.exe first on PATH. wsl.exe
# is Windows-only; the stand-in (wsl-stub/wsl) runs the command line the
# server gives it in the container's own Linux, as wsl.exe runs it in the
# distribution's shell (see its comments), so the LVM and APFS mounters and
# browse_wsl_path get past "WSL not available". No server code changes.
FROM cirt AS wsl-stub
COPY --chmod=755 servers/cyber-incident-triage/wsl-stub/wsl /usr/local/bin/wsl

# The default image: the cirt stage as it is.
FROM cirt
