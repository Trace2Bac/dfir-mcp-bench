# One regipy variant: regipy's source at REF with the listed patches, the
# regipy library installed editable with its "full" extra (libfwsi-python and
# libfwps-python, which the shellbag plugins use) and mcp, in its own
# virtualenv on top of BASE_IMAGE, at the versions in constraints.txt.
# The MCP server is regipy_mcp_server/server.py in the repository; it is not
# packaged, and is run from the source tree as its README and
# claude_desktop_config.example.json do (python server.py --hives-dir ...).
# The library is installed editable so the server imports the analysed
# source. The libyal bindings have no Linux wheel for this Python and arch and
# are compiled from their sdists, so gcc, make and the Python headers are
# installed for that step only. The optional Rust backend (regipy-rs) is not
# installed: the server uses regipy.registry.RegistryHive, the pure Python
# parser.
#
# regipy publishes no image. BASE_IMAGE is mulder's release image, used for
# what every claude-code run shares (the Claude Code binary bundled with its
# Claude Agent SDK, Python 3.12, uv and the entrypoint that runs as the mulder
# user). mulder itself is not used. The server runs no external program and
# calls no outside service: every tool parses hive files with regipy.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/regipy/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/mkorman90/regipy.git

COPY servers/regipy/patches/ /tmp/bench-patches/
COPY servers/regipy/constraints.txt /tmp/regipy-constraints.txt

# apt reads the base image's third-party lists except zeek.list: an expired key
# on that repository fails the whole update, and python3.12-dev comes from the
# deadsnakes list, so the lists cannot all be left out as servers/findevil does.
RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/regipy; \
    mv /tmp/src /opt/regipy; \
    mkdir -p /tmp/apt-parts; \
    cp /etc/apt/sources.list.d/*.list /tmp/apt-parts/; \
    rm -f /tmp/apt-parts/zeek.list; \
    apt-get -o Dir::Etc::SourceParts=/tmp/apt-parts update -qq; \
    DEBIAN_FRONTEND=noninteractive apt-get -o Dir::Etc::SourceParts=/tmp/apt-parts install -y -qq --no-install-recommends \
        gcc libc6-dev make python3.12-dev >/dev/null; \
    uv venv -q /opt/regipy/.venv --python python3; \
    uv pip install -q --no-cache --python /opt/regipy/.venv/bin/python \
        -c /tmp/regipy-constraints.txt --build-constraint /tmp/regipy-constraints.txt \
        -e '/opt/regipy[full]' mcp; \
    DEBIAN_FRONTEND=noninteractive apt-get -o Dir::Etc::SourceParts=/tmp/apt-parts purge -y -qq --auto-remove gcc libc6-dev make python3.12-dev >/dev/null; \
    rm -rf /var/lib/apt/lists/* /tmp/apt-parts; \
    /opt/regipy/.venv/bin/python -c 'import pyfwsi, pyfwps, regipy, mcp.server.fastmcp'

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
