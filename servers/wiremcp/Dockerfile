# One WireMCP variant: WireMCP's source at REF with the listed patches, its
# npm dependencies installed with `npm ci` from servers/wiremcp/package-lock.json,
# run with node as its README does (node index.js), on top of BASE_IMAGE.
#
# WireMCP publishes no image and has no lock file: package.json gives only
# caret ranges (@modelcontextprotocol/sdk ^1.8.0, axios ^1.8.4, which ^5.0.0,
# zod ^3.24.2, ...). The bench's lock file was resolved from that
# package.json with `npm install --package-lock-only --before=2026-11-24`,
# the day the matrix analysed it, so the versions are those a user
# installing it then would get (sdk 1.32.2, axios 1.21.1, zod 3.25.76).
#
# BASE_IMAGE is mulder's release image, used for what every claude-code run
# shares (the Claude Code binary bundled with its Claude Agent SDK, Python
# 3.12, uv and the entrypoint) and for tshark (Wireshark 3.6.2 from Ubuntu
# 22.04), the only program the server runs. It finds tshark with `which`,
# then at fixed paths (/usr/bin/tshark, ...). mulder itself is not used.
#
# check_threats and check_ip_threats download the URLhaus list from
# https://urlhaus.abuse.ch/downloads/text/ with axios; the URL is fixed in
# index.js. axios honours HTTPS_PROXY/HTTP_PROXY/NO_PROXY, so a PoC points
# them at its stand-in server.
#
# The four capture tools (capture_packets, get_summary_stats,
# get_conversations, check_threats) run `tshark -i <interface>`, which the
# mulder user the bench runs as may not do (dumpcap has no capture
# capability here); analyze_pcap, extract_credentials and check_ip_threats
# read a file or the URLhaus list only.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/wiremcp/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/0xKoda/WireMCP.git
ARG TARGETARCH

# Node.js 22, the LTS line current at the analysis (and the one sift-kernel's
# image uses). v22.22.3, as in servers/sift-kernel/Dockerfile.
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

COPY servers/wiremcp/patches/ /tmp/bench-patches/
COPY servers/wiremcp/package-lock.json /tmp/wiremcp-package-lock.json

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/wiremcp; \
    mv /tmp/src /opt/wiremcp; \
    cp /tmp/wiremcp-package-lock.json /opt/wiremcp/package-lock.json; \
    cd /opt/wiremcp; \
    npm ci --no-audit --no-fund --loglevel=error; \
    rm -rf /root/.npm; \
    node -e 'require("@modelcontextprotocol/sdk/server/mcp.js"); require("axios")'

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation
