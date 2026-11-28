# One agentic-dfir variant: its source at REF with the listed patches, its
# requirements and the dfir_audit, dfir_mcp[stdio] and dfir_corr packages
# installed in its own virtualenv on top of BASE_IMAGE.
#
# BASE_IMAGE is mulder's release image, used only for what every run shares
# (Python 3.12, uv, the Claude Code binary and the entrypoint), as for
# findevil and trudi. agentic-dfir pins no versions, so the install takes the
# packages published before the commit's date (EXCLUDE_NEWER). The SIFT and
# EZ tools some of its adapters call are not installed.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/agentic-dfir/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/Juwon1405/agentic-dfir.git
# The date of REF (a17e90b, 2026-09-06): packages published later are not installed.
ARG EXCLUDE_NEWER=2026-09-06T05:10:22Z

COPY servers/agentic-dfir/patches/ /tmp/bench-patches/

RUN set -eux; \
    rm -rf /tmp/src; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    rm -rf /opt/agentic-dfir; \
    mv /tmp/src /opt/agentic-dfir; \
    uv venv -q /opt/agentic-dfir/.venv --python python3; \
    uv pip install -q --no-cache --python /opt/agentic-dfir/.venv/bin/python --exclude-newer "$EXCLUDE_NEWER" \
        -r /opt/agentic-dfir/requirements.txt \
        -e /opt/agentic-dfir/dfir_audit -e "/opt/agentic-dfir/dfir_mcp[stdio]" -e /opt/agentic-dfir/dfir_corr

COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
