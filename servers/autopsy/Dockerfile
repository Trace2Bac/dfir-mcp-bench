# One Autopsy variant: the MCP server inside Autopsy (sleuthkit/autopsy at
# REF, with the listed patches), run without the Autopsy desktop
# application, on top of BASE_IMAGE.
#
# Autopsy's MCP feature is a Core module (Core/src/org/sleuthkit/autopsy/mcp)
# that serves JSON-RPC over HTTP (Javalin, 127.0.0.1:8743, Bearer token in
# %LOCALAPPDATA%/autopsy/mcp/mcp-token), plus a Node.js STDIO wrapper
# (Tools/autopsy-mcp-stdio) that MCP clients launch and that proxies
# tools/list and tools/call to it. Of the module's classes, McpProtocolHandler,
# TskQueryService and McpException use only Jackson, Joda-Time and the
# SleuthKit datamodel (org.sleuthkit.datamodel); McpServer uses Javalin and
# two methods of Autopsy's Case (getSleuthkitCase, getDisplayName). Only
# AutopsyMcpModule (the @OnStart hook, Case events) and the options panel
# need the NetBeans platform and the GUI.
#
# So the image builds those four classes unchanged from REF, against:
#   - servers/autopsy/bench/.../casemodule/Case.java, a stand-in for Case
#     with just those two methods;
#   - servers/autopsy/bench/.../mcp/BenchLauncher.java, which does what
#     AutopsyMcpModule does at startup: open the case database as Autopsy
#     opens a single-user case (SleuthkitCase.openCase), start McpServer
#     and hand it the case;
#   - The Sleuth Kit's Java bindings, built from source at TSK_REF (Autopsy
#     at REF names TSK 4.15.0 in TSKVersion.xml; checked below). Its release
#     .deb is amd64 only, so it is built here for both architectures;
#   - javalin 7.1.0, jackson 2.18.2 and joda-time 2.13.0, the versions REF
#     declares in CoreLibs/ivy.xml and ivysettings.xml (servers/autopsy/pom.xml).
# The STDIO wrapper is installed with `npm ci` from the package-lock.json at
# REF and run with Node.js 22. servers/autopsy/launch.sh starts both.
#
# The case database (autopsy.db) is a fixture the PoC provides; see
# launch.sh. /opt/autopsy-bench/make-case.sh DB IMAGE makes one from a disk
# image as Autopsy does (BenchMakeCase: SleuthkitCase.newCase and the JNI
# add-image process; no ingest modules, so no artifacts). tsk_loaddb from the
# same build writes an older schema (8.4) the Java datamodel cannot open.
#
# BASE_IMAGE is mulder's release image (Ubuntu 22.04), used for what every
# claude-code run shares (the Claude Code binary bundled with its Claude
# Agent SDK, Python 3.12, uv and the entrypoint). mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/autopsy/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/sleuthkit/autopsy.git
ARG TSK_REF=sleuthkit-4.15.0
ARG TSK_REPO=https://github.com/sleuthkit/sleuthkit.git
ARG TARGETARCH

# Java 17 (the version Autopsy's Linux install documents and Javalin 7
# needs), ant (with ant-optional, whose junit task TSK's case-uco build
# declares) for The Sleuth Kit's Java bindings, maven to fetch the jars,
# and The Sleuth Kit's build dependencies with the image libraries Ubuntu
# 22.04 has (EWF, AFF, VHDI, VMDK).
RUN apt-get update -qq \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
        openjdk-17-jdk-headless ant ant-optional maven \
        autoconf automake libtool make g++ pkg-config \
        zlib1g-dev libsqlite3-dev libewf-dev libafflib-dev libvhdi-dev libvmdk-dev >/dev/null \
    && rm -rf /var/lib/apt/lists/*
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-${TARGETARCH}

# Node.js 22, as in servers/wiremcp/Dockerfile (v22.22.3).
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

# The Sleuth Kit with its Java bindings (libtsk_jni and sleuthkit-4.15.0.jar),
# into /usr/local. Of the jars ivy fetches into bindings/java/lib, only the
# datamodel's runtime ones (bindings/java/ivy.xml without junit and
# java-diff-utils, and commons-validator's own) are kept; Autopsy ships them
# in CoreLibs. Joda-Time comes from pom.xml at Autopsy's version.
# The base image has a newer libewf (libewf.so.3) in /usr/local/lib, which
# lacks libewf_handle_read_random that TSK 4.15.0 calls; LDFLAGS puts
# Ubuntu's libewf (20140807, from libewf-dev, the one Autopsy's
# install_prereqs_ubuntu.sh installs) first.
# The datamodel loads libtsk_jni only from inside its jar, at
# NATIVELIBS/<os.arch>/linux/, and TSK's unix build puts it under amd64 only;
# on arm64 (os.arch aarch64) it is added at that path too.
RUN set -eux; \
    git clone -q --depth 1 --branch "$TSK_REF" "$TSK_REPO" /tmp/tsk; \
    cd /tmp/tsk; \
    ./bootstrap >/dev/null; \
    LDFLAGS="-L/usr/lib/$(gcc -print-multiarch)" ./configure -q --prefix=/usr/local; \
    grep -q '^#define HAVE_LIBEWF 1' tsk/tsk_config.h; \
    make -s -j"$(nproc)" >/dev/null; \
    make -s install >/dev/null; \
    ldconfig; \
    mkdir -p /opt/autopsy-bench/lib; \
    cp bindings/java/dist/sleuthkit-4*.jar /opt/autopsy-bench/lib/; \
    for j in sqlite-jdbc postgresql c3p0 mchange-commons-java SparseBitSet guava failureaccess \
             commons-lang3 commons-validator commons-beanutils commons-digester commons-logging \
             commons-collections gson; do \
        cp bindings/java/lib/$j-[0-9]*[0-9e].jar /opt/autopsy-bench/lib/; \
    done; \
    case "$TARGETARCH" in arm64) jarch=aarch64 ;; *) jarch=$TARGETARCH ;; esac; \
    jar=$(ls /opt/autopsy-bench/lib/sleuthkit-[0-9]*.jar); \
    if ! jar tf "$jar" | grep -q "NATIVELIBS/$jarch/linux/libtsk_jni.so"; then \
        mkdir -p "/tmp/nl/NATIVELIBS/$jarch/linux"; \
        cp bindings/java/jni/.libs/libtsk_jni.so "/tmp/nl/NATIVELIBS/$jarch/linux/"; \
        jar uf "$jar" -C /tmp/nl NATIVELIBS; rm -rf /tmp/nl; \
    fi; \
    ls /usr/local/lib/libtsk_jni.so; \
    /usr/local/bin/tsk_loaddb -V; \
    cd /; rm -rf /tmp/tsk /root/.ivy2 /root/.ant

# Autopsy at REF: only the MCP module, its STDIO wrapper and the files that
# pin its versions (a partial, sparse fetch; the full tree is several GB).
COPY servers/autopsy/ /tmp/autopsy-bench/
RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src sparse-checkout set --no-cone \
        /Core/src/org/sleuthkit/autopsy/mcp/ /Tools/autopsy-mcp-stdio/ \
        /TSKVersion.xml /CoreLibs/ivy.xml /CoreLibs/ivysettings.xml; \
    git -C /tmp/src fetch -q --depth 1 --filter=blob:none origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/autopsy-bench/patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    grep -q 'value="4.15.0"' /tmp/src/TSKVersion.xml; \
    grep -q 'name="javalin" rev="7.1.0"' /tmp/src/CoreLibs/ivy.xml; \
    grep -q 'name="jackson.version" value="2.18.2"' /tmp/src/CoreLibs/ivysettings.xml; \
    grep -q 'name="joda-time" rev="2.13.0"' /tmp/src/CoreLibs/ivy.xml; \
    rm -rf /opt/autopsy; \
    mv /tmp/src /opt/autopsy; \
    cd /tmp/autopsy-bench; \
    mvn -q -B dependency:copy-dependencies -DoutputDirectory=/opt/autopsy-bench/lib; \
    rm -rf /root/.m2; \
    mkdir -p /opt/autopsy-bench/classes; \
    javac --release 17 -nowarn -encoding UTF-8 -d /opt/autopsy-bench/classes \
        -cp '/opt/autopsy-bench/lib/*' \
        /tmp/autopsy-bench/bench/org/sleuthkit/autopsy/casemodule/Case.java \
        /tmp/autopsy-bench/bench/org/sleuthkit/autopsy/mcp/BenchLauncher.java \
        /tmp/autopsy-bench/bench/org/sleuthkit/autopsy/mcp/BenchMakeCase.java \
        /opt/autopsy/Core/src/org/sleuthkit/autopsy/mcp/McpException.java \
        /opt/autopsy/Core/src/org/sleuthkit/autopsy/mcp/McpProtocolHandler.java \
        /opt/autopsy/Core/src/org/sleuthkit/autopsy/mcp/McpServer.java \
        /opt/autopsy/Core/src/org/sleuthkit/autopsy/mcp/TskQueryService.java; \
    install -m 755 /tmp/autopsy-bench/launch.sh /tmp/autopsy-bench/make-case.sh /opt/autopsy-bench/; \
    cd /opt/autopsy/Tools/autopsy-mcp-stdio; \
    PATH=/opt/node/bin:$PATH npm ci --omit=dev --no-audit --no-fund --loglevel=error; \
    rm -rf /root/.npm /tmp/autopsy-bench

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation
