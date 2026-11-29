# One Camel variant: Camel's source at REF with the listed patches, built
# with the .NET 9 SDK as its ./build script does (dotnet build
# src/Camel.CLI/Camel.CLI.csproj -c Release), on top of BASE_IMAGE. Its MCP
# server is run in local mode (camel server --local), the mode it uses when
# installed on the SIFT Workstation; the SSH mode, which runs every tool on a
# remote SIFT host, is not set up.
#
# Camel publishes no image and is a C# server for a SIFT Workstation.
# BASE_IMAGE is mulder's release image, used for what every claude-code run
# shares (the Claude Code binary bundled with its Claude Agent SDK, Python
# 3.12, uv and the entrypoint) and for the SIFT tools Camel runs: The Sleuth
# Kit, libewf, Plaso, Volatility 3, YARA, tshark, Suricata, bulk_extractor,
# foremost, scalpel, photorec, ClamAV, hindsight, and Eric Zimmerman's tools
# under /opt/zimmermantools with the .NET 10 runtime. mulder itself is not
# used.
#
# Camel runs each tool by the absolute path in its appsettings.json
# (Tools:<toolkit>:<tool>:Command, SIFT's paths), with `sudo` when the tool's
# Sudo is true. Where the base image has a tool elsewhere, a link at the
# configured path points to it.
#
# On first use of a toolkit, Camel installs what a SIFT image may lack with
# wget and apt-get (Toolkit.InstallMissingTools). Everything it would fetch is
# installed here, so each check finds its file and nothing is downloaded while
# the server runs.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/camel/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE} AS camel

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/allisterb/Camel.git
ARG TARGETARCH

# .NET SDK 9.0.317 (runtime 9.0.19), the last 9.0 release before the analysed
# commit's day (63f4cb2, 2026-08-27); Camel targets net9.0 and the base image
# has only the .NET 10 runtime. Kept in /opt/dotnet9 so the base image's
# dotnet, which runs the EZ Tools (net10.0), is unchanged.
RUN set -eux; \
    case "$TARGETARCH" in \
        arm64) a=arm64; sum=fdf30fe705c91304d890115e955f738055f8c0885ea9891e7df1153321120fa2c38b6ae4dd132f871cb8facc0d1fabbd2b25ddd53d0a5b4293aa85d296e3b98d ;; \
        amd64) a=x64; sum=145bf69dcb88c4b905feb531cfdd7894a75fc875d2a030e958a13d1fb1131521c8cebd8a8a6e0fbd1a433ebae9cde86356b6adad07b1ad81efb92b36ff8a3333 ;; \
        *) echo "unsupported arch $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/dotnet.tar.gz "https://builds.dotnet.microsoft.com/dotnet/Sdk/9.0.317/dotnet-sdk-9.0.317-linux-$a.tar.gz"; \
    echo "$sum  /tmp/dotnet.tar.gz" | sha512sum -c -; \
    mkdir -p /opt/dotnet9; \
    tar -xzf /tmp/dotnet.tar.gz -C /opt/dotnet9; \
    rm /tmp/dotnet.tar.gz; \
    DOTNET_CLI_TELEMETRY_OPTOUT=1 /opt/dotnet9/dotnet --version

# Tools Camel runs that the base image lacks, from Ubuntu 22.04:
# - sudo, which Camel runs tools marked Sudo with. SIFT's user may run it
#   without a password; so may every user here.
# - tcptrace, ngrep, p0f (PacketAnalysis), extundelete (DiskAnalysis),
#   pffinfo (pff-tools), esedbinfo and esedbexport (libesedb-utils, which
#   WindowsAnalysis would apt-get install), sqlite3, and unzip.
# - rip.pl (regripper), run by name. Debian's package installs it as
#   /usr/bin/regripper; it is linked under the SIFT name.
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        sudo tcptrace ngrep p0f extundelete pff-tools libesedb-utils sqlite3 unzip regripper >/dev/null \
    && rm -rf /var/lib/apt/lists/* \
    && echo 'ALL ALL=(ALL:ALL) NOPASSWD: ALL' > /etc/sudoers.d/camel \
    && chmod 440 /etc/sudoers.d/camel \
    && { command -v rip.pl >/dev/null || ln -s "$(command -v regripper)" /usr/local/bin/rip.pl; }

# Links at the paths in Camel's appsettings.json to where the base image has
# these tools (/bin is /usr/bin on Ubuntu 22.04), and Plaso's filter and tag
# files where SIFT has them (TimelineAnalysisWorkflow).
RUN set -eux; \
    mkdir -p /opt/volatility3/bin /usr/share/plaso; \
    ln -s /usr/local/bin/vol /opt/volatility3/bin/vol; \
    for t in ewfinfo ewfverify ewfmount bulk_extractor nfdump; do ln -s "/usr/local/bin/$t" "/usr/bin/$t"; done; \
    for t in log2timeline psort pinfo psteal image_export; do ln -s "/usr/local/bin/$t" "/usr/bin/$t.py"; done; \
    d=$(python3 -c 'import os, plaso; print(os.path.dirname(plaso.__file__))')/data; \
    ln -s "$d/filter_windows.yaml" "$d/tag_windows.txt" /usr/share/plaso/

# What Toolkit.InstallMissingTools would fetch on first use:
# - WindowsAnalysis: RECmd is in the base image; its DFIRBatch.reb is copied
#   out of BatchExamples (the same file as RECmd's master at the analysed
#   commit's day, 3b6c153). lolbas.json is downloaded from where Camel gets
#   it; the site serves only its latest build, so it is not pinned.
# - Yara: the Yara-Rules pack at /opt/yara-rules, from master as of the
#   analysed commit (0f93570, its last commit, 2022-04-12), flattened as
#   Camel's InstallGithubRepoZip does.
# - Timeline: hayabusa 3.9.0, the release Camel names, for this platform
#   (Camel's URL is the x64 build), extracted to /opt/hayabusa and linked to
#   /usr/local/bin/hayabusa as Camel does. It replaces the base image's 3.8.1
#   in /opt/hayabusa, which mulder uses and Camel does not.
#   On amd64 the gnu build needs glibc 2.38 and the base image has 2.35, so
#   the musl build of the same release is used there, as the base image's
#   3.8.1 is.
# - PacketAnalysis: tshark and suricata are in the base image. Camel runs
#   suricata with no -c, so it reads /etc/suricata/suricata.yaml, which the
#   base image lacks: it is made from suricata 7.0.7's suricata.yaml.in (the
#   base image's suricata) with the values its configure puts in, with the
#   classification, reference and threshold files `make install-conf` adds.
#   Its rules file, /var/lib/suricata/rules/suricata.rules, is made with
#   suricata-update as Camel does, but from the base image's ET Open rules in
#   /etc/suricata/rules instead of a fresh download (so it stays the same
#   from build to build). suricata-update leaves that folder readable only
#   by root; it is opened to all, because Camel checks for the file without
#   sudo and would otherwise run suricata-update (a download) every session.
#   On amd64 the base image has Suricata 8.0.8 from its Ubuntu package, with
#   /etc/suricata/suricata.yaml, the classification, reference and threshold
#   files and /usr/bin/suricata-update, and no /opt/suricata: there the
#   packaged files are used and only the rules file is made, the same way.
RUN set -eux; \
    cp /opt/zimmermantools/RECmd/BatchExamples/DFIRBatch.reb /opt/zimmermantools/RECmd/DFIRBatch.reb; \
    curl -fsSL -o /opt/zimmermantools/lolbas.json https://lolbas-project.github.io/api/lolbas.json; \
    python3 -c 'import json; json.load(open("/opt/zimmermantools/lolbas.json"))'; \
    curl -fsSL -o /tmp/yara-rules.zip https://github.com/Yara-Rules/rules/archive/0f93570194a80d2f2032869055808b0ddcdfb360.zip; \
    rm -rf /tmp/yara-rules; unzip -q /tmp/yara-rules.zip -d /tmp/yara-rules; \
    mkdir -p /opt/yara-rules; mv /tmp/yara-rules/*/* /opt/yara-rules/; \
    rm -rf /tmp/yara-rules /tmp/yara-rules.zip; test -f /opt/yara-rules/index.yar; \
    case "$TARGETARCH" in \
        arm64) h=hayabusa-3.9.0-lin-aarch64-gnu; sum=4a7eab0b701b4454391b5a02098160af83f0d99cafa889d7160a59251fa98af6 ;; \
        amd64) h=hayabusa-3.9.0-lin-x64-musl; sum=c2fa65e4f255db17615c7c9d0acc9030c27db73f27b097499718930a48e420a3 ;; \
    esac; \
    curl -fsSL -o /tmp/hayabusa.zip "https://github.com/Yamato-Security/hayabusa/releases/download/v3.9.0/$h.zip"; \
    echo "$sum  /tmp/hayabusa.zip" | sha256sum -c -; \
    unzip -o -q /tmp/hayabusa.zip -d /opt/hayabusa; rm /tmp/hayabusa.zip; \
    chmod 755 "/opt/hayabusa/$h"; ln -sf "/opt/hayabusa/$h" /usr/local/bin/hayabusa; \
    /usr/local/bin/hayabusa help | head -1; \
    if [ "$TARGETARCH" = amd64 ]; then \
        mkdir -p /var/log/suricata; \
        tar -czf /tmp/et-open.tar.gz -C /etc/suricata rules; \
        /usr/bin/suricata-update -q --url file:///tmp/et-open.tar.gz; \
    else \
        curl -fsSL -o /tmp/suricata.tar.gz https://www.openinfosecfoundation.org/download/suricata-7.0.7.tar.gz; \
        echo "26d0a36194d53080fc8b09b999b2b5a83c4049f40ad07ef6ae69c7225a728b86  /tmp/suricata.tar.gz" | sha256sum -c -; \
        tar -xzf /tmp/suricata.tar.gz -C /tmp suricata-7.0.7/suricata.yaml.in suricata-7.0.7/etc/classification.config \
            suricata-7.0.7/etc/reference.config suricata-7.0.7/threshold.config; \
        sed -e 's|@PACKAGE_VERSION@|7.0.7|; s|@MAJOR_MINOR@|7.0|' \
            -e 's|@e_logdir@|/var/log/suricata/|; s|@e_enable_evelog@|yes|g; s|@e_rundir@|/var/run/suricata/|g' \
            -e 's|@e_sysconfdir@|/etc/suricata/|g; s|@e_defaultruledir@|/var/lib/suricata/rules|' \
            -e 's|@e_magic_file_comment@|#|; s|@e_magic_file@||' \
            /tmp/suricata-7.0.7/suricata.yaml.in > /etc/suricata/suricata.yaml; \
        if grep -n '@[A-Za-z_]*@' /etc/suricata/suricata.yaml; then exit 1; fi; \
        cp /tmp/suricata-7.0.7/etc/classification.config /tmp/suricata-7.0.7/etc/reference.config \
            /tmp/suricata-7.0.7/threshold.config /etc/suricata/; \
        rm -rf /tmp/suricata.tar.gz /tmp/suricata-7.0.7; \
        mkdir -p /var/log/suricata; \
        tar -czf /tmp/et-open.tar.gz -C /etc/suricata rules; \
        /opt/suricata/bin/suricata-update -q --url file:///tmp/et-open.tar.gz; \
    fi; \
    rm /tmp/et-open.tar.gz; \
    chmod 755 /var/lib/suricata/rules; \
    test -s /var/lib/suricata/rules/suricata.rules

COPY servers/camel/patches/ /tmp/bench-patches/

# Camel's source at REF with its Expect.NET submodule (a project reference of
# Camel.Environments) at the commit REF records; the other submodule,
# protocol-sift-camel, is its Claude Code plugin and is not needed. NuGet
# packages are the exact versions the .csproj files name. The build output
# folder is left writable: Camel writes its log (Camel-.log) next to its
# assembly.
RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    sub=$(git -C /tmp/src ls-tree HEAD ext/Expect.NET | awk '{print $3}'); \
    git init -q /tmp/src/ext/Expect.NET; \
    git -C /tmp/src/ext/Expect.NET remote add origin https://github.com/allisterb/Expect.NET.git; \
    git -C /tmp/src/ext/Expect.NET fetch -q --depth 1 origin "$sub"; \
    git -C /tmp/src/ext/Expect.NET checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/camel; \
    mv /tmp/src /opt/camel; \
    cd /opt/camel; \
    DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_CLI_HOME=/tmp/dotnet-home \
        /opt/dotnet9/dotnet build src/Camel.CLI/Camel.CLI.csproj -c Release -nologo -v q; \
    rm -rf /tmp/dotnet-home /root/.nuget /root/.local/share/NuGet; \
    test -f src/Camel.CLI/bin/Release/net9.0/Camel.CLI.dll; \
    chmod a+w src/Camel.CLI/bin/Release/net9.0

# On amd64 the Ubuntu suricata package makes /etc/suricata 0750
# suricata:suricata and /var/lib/suricata 2770, so a user other than root
# (the PoCs run as uid 1000) cannot read suricata.yaml or the rules and
# Suricata exits at once. Both folders are opened for reading there. On arm64
# they are already 755 and nothing changes. A layer of its own, so the arm64
# layers above stay cached.
RUN if [ "$TARGETARCH" = amd64 ]; then chmod o+rx /etc/suricata /var/lib/suricata; fi

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation

# TARGET=ssh: the same image with OpenSSH's server, for PoCs of Camel's SSH
# mode (camel server --ssh), where every tool runs on a remote SIFT host. A
# PoC starts sshd in the container as that host, on 127.0.0.1, with its own
# host keys, user and made-up password; nothing is configured here.
FROM camel AS ssh
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        openssh-server >/dev/null \
    && rm -rf /var/lib/apt/lists/* /etc/ssh/ssh_host_*

# The default image: the camel stage as it is.
FROM camel
