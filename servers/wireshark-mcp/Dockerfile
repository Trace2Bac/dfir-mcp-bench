# One Wireshark-MCP variant: its source at REF with the listed patches,
# installed from its uv.lock with its optional extras (yara, geoip) in its own
# virtualenv on top of BASE_IMAGE.
#
# BASE_IMAGE is mulder's release image, used only for what every run shares
# (Python 3.12, uv, the Claude Code binary and the entrypoint), as for
# findevil and trudi. tshark comes from the base image's distribution, so its
# version can differ from the upstream image (python:3.12-slim-bookworm).
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/wireshark-mcp/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/bx33661/Wireshark-MCP.git

# apt reads only the Ubuntu sources, not the base image's third-party lists in
# /etc/apt/sources.list.d: an expired key on one of them (zeek) fails the whole
# update, and tshark comes from Ubuntu anyway (as in servers/findevil).
RUN echo "wireshark-common wireshark-common/install-setuid boolean false" | debconf-set-selections \
    && mkdir -p /tmp/no-apt-parts \
    && apt-get -o Dir::Etc::SourceParts=/tmp/no-apt-parts update -qq \
    && DEBIAN_FRONTEND=noninteractive apt-get -o Dir::Etc::SourceParts=/tmp/no-apt-parts \
        install -y -qq --no-install-recommends tshark >/dev/null \
    && rm -rf /var/lib/apt/lists/* /tmp/no-apt-parts

COPY servers/wireshark-mcp/patches/ /tmp/bench-patches/

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/wireshark-mcp; \
    mv /tmp/src /opt/wireshark-mcp; \
    cd /opt/wireshark-mcp; \
    UV_PROJECT_ENVIRONMENT=/opt/wireshark-mcp/.venv uv sync -q --frozen --no-dev --extra all --python python3

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
