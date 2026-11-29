# One mcp-velociraptor variant: mcp-velociraptor's source at REF with the
# listed patches, installed in its own virtualenv (requirements.txt, at the
# versions in constraints.txt, since it pins none) on top of BASE_IMAGE.
#
# mcp-velociraptor is a bridge to a Velociraptor server's gRPC API; it has no
# forensic tools of its own. The image adds the Velociraptor 0.77.1 release
# binary (2026-06-23, the last release before the analysed commit of
# 2026-06-29; linux-amd64 or linux-arm64 by TARGETARCH, sha256 pinned), and
# servers/mcp-velociraptor/launch.py starts a server and one client
# (endpoint) from it in the container and then the bridge on that server's
# API client config. Velociraptor's own artifacts run on that client, which is
# a Linux container: Windows and macOS artifacts have nothing to read there.
#
# mcp-velociraptor publishes no image. BASE_IMAGE is mulder's release image,
# used only for what every claude-code run shares: the Claude Code binary
# bundled with its Claude Agent SDK, Python 3.12, uv and the entrypoint that
# runs as the mulder user. mulder itself is not used.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/mcp-velociraptor/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG TARGETARCH
ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/mgreen27/mcp-velociraptor.git

RUN set -eux; \
    case "$TARGETARCH" in \
        amd64) sum=6636020f3ce03ea4eff5d5b96d635c400e51d2636c823a8f0bd458ddc7c4d28a ;; \
        arm64) sum=a0377f261f85314b692b2fbba980af58fc562e3ab085a293dd2ef3e6f8175669 ;; \
        *) echo "no Velociraptor release for $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /usr/local/bin/velociraptor \
        "https://github.com/Velocidex/velociraptor/releases/download/v0.77.1/velociraptor-v0.77.1-linux-$TARGETARCH"; \
    echo "$sum  /usr/local/bin/velociraptor" | sha256sum -c -; \
    chmod 755 /usr/local/bin/velociraptor; \
    velociraptor version | grep -q '^version: 0.77.1$'

COPY servers/mcp-velociraptor/patches/ /tmp/bench-patches/
COPY servers/mcp-velociraptor/constraints.txt /tmp/mcp-velociraptor-constraints.txt

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/mcp-velociraptor; \
    mv /tmp/src /opt/mcp-velociraptor; \
    UV_PYTHON_INSTALL_DIR=/opt/uv-python uv venv -q /opt/mcp-velociraptor/.venv --python 3.12 --python-preference only-managed; \
    uv pip install -q --no-cache --python /opt/mcp-velociraptor/.venv/bin/python \
        -r /opt/mcp-velociraptor/requirements.txt -c /tmp/mcp-velociraptor-constraints.txt

COPY servers/mcp-velociraptor/launch.py /opt/mcp-velociraptor-bench/launch.py
COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
