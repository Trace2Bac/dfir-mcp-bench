# A variant built on another variant's image (ON= in its .env): PATCHES are
# applied to the server's source where the image runs it from (SRC, in
# servers/<server>/overlay.env), so the new image differs from the one below
# it only by the files the patches change. bench.sh build uses this file for a
# variant with ON=; other variants are built from source by the server's own
# Dockerfile.
#
# For servers that run their source as installed (an editable install,
# PYTHONPATH, or tsx on the TypeScript source), and for a compiled server
# whose CHECK rebuilds it from SRC (Camel). A patch that changes
# dependencies needs the server's own Dockerfile.
ARG FROM_IMAGE
FROM ${FROM_IMAGE}

ARG SERVER
ARG SRC
ARG PATCHES=""
ARG CHECK=""
ARG RUN_USER=root

USER root
COPY servers/${SERVER}/patches/ /tmp/bench-patches/
# Apply each patch, then make sure each is in the files (it applies in
# reverse), and run the server's CHECK that SRC is the code it runs.
RUN set -eu; \
    [ -n "$PATCHES" ] || { echo "no PATCHES" >&2; exit 1; }; \
    for p in $PATCHES; do git -c safe.directory='*' -C "$SRC" apply "/tmp/bench-patches/$p"; done; \
    for p in $PATCHES; do git -c safe.directory='*' -C "$SRC" apply --check -R "/tmp/bench-patches/$p"; done; \
    if [ -n "$CHECK" ]; then sh -c "$CHECK"; fi; \
    rm -rf /tmp/bench-patches
USER ${RUN_USER}
