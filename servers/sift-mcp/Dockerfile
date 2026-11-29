# One sift-mcp variant: the sift-mcp monorepo (Valhuntir's SIFT side) at REF
# with the listed patches, installed as its setup-sift.sh installs it: one
# virtualenv with every package editable (forensic-knowledge, sift-common,
# forensic-mcp, sift-mcp, sift-gateway, case-mcp, report-mcp,
# case-dashboard, windows-triage, forensic-rag, opencti) and vhir-cli from
# the Valhuntir repository, every third-party package at the version and hash
# in the repository's own CPU lock (deps/vhir-cpu.lock, as
# `setup-sift.sh` without --gpu uses it, with `--torch-backend cpu`).
#
# The bench talks to the gateway, the one MCP endpoint a client of this
# install is given: servers/sift-mcp/launch.py writes ~/.vhir/gateway.yaml
# as setup-sift.sh writes it (the seven local stdio backends), starts
# `python -I -m sift_gateway` as start-gateway.sh does, and relays MCP stdio
# to the gateway's Streamable HTTP endpoint (/mcp) with the examiner's key.
#
# sift-mcp publishes no image and targets a SANS SIFT Workstation. BASE_IMAGE
# is mulder's release image, used for what every claude-code run shares (the
# Claude Code binary bundled with its Claude Agent SDK, Python 3.12, uv and
# the entrypoint that runs as the mulder user) and for the SIFT tools
# sift-mcp's catalog runs: Volatility 3 (vol), The Sleuth Kit (fls, icat,
# mmls, blkls, mactime), libewf, libvshadow, Plaso, YARA, ssdeep, binwalk,
# exiftool, hashdeep, dc3dd, 7z, bulk_extractor, tshark, zeek, RegRipper,
# Hayabusa (/opt/hayabusa; its rules are added below) and Eric Zimmerman's
# tools under /opt/zimmermantools with the .NET 10 runtime. mulder itself is
# not used. The packages' Python requirements carry no exact pins of their
# own; the lock is the repository's, as of the analysed commit, so no
# constraints file is added here.
#
# Not installed: sudo (mounting runs as the mulder user and fails in an
# unprivileged container either way), OpenSearch and opensearch-mcp (an
# optional backend that needs its own OpenSearch server), and the remote
# backends (wintools-mcp, remnux-mcp). OpenCTI is a remote service: the
# threat-intel backend is configured with the address launch.py is given,
# where a PoC runs its stand-in.
#
# Built by `./bench.sh build <variant>`, which reads the build arguments from
# servers/sift-mcp/variants/<variant>.env.

ARG BASE_IMAGE
FROM ${BASE_IMAGE}

ARG REF
ARG PATCHES=""
ARG REPO=https://github.com/AppliedIR/sift-mcp.git
# Valhuntir (vhir-cli, which case-mcp, report-mcp and case-dashboard import),
# cloned beside sift-mcp by setup-sift.sh. This is its last commit before the
# analysed commit (2026-10-24): d9ab927 of 2026-10-21.
ARG VHIR_REPO=https://github.com/AppliedIR/Valhuntir.git
ARG VHIR_REF=d9ab9279203c43b3e753fe3ebb60aca294b464d1
# The release bundles the installer downloads on its first run (see below).
ARG RAG_INDEX_TAG=rag-index-v2026.03.01
ARG TRIAGE_DB_TAG=triage-db-v2026.11.12
# 1 also installs windows-triage's registry baseline (known_good_registry.db,
# used by check_registry), which SIFT builds from source; 0 leaves it out.
ARG TRIAGE_REGISTRY_DB=1

# Catalog tools the base image lacks (jq, unzip, xxd) and the SIFT names
# the catalog runs that the base image has under other names. Each is a link
# and changes nothing else:
# - log2timeline.py and psort.py, Plaso's SIFT names.
# - rip.pl, RegRipper's SIFT name (Ubuntu's regripper package installs it as
#   /usr/bin/regripper).
RUN set -eux; \
    apt-get update -q; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y -q --no-install-recommends jq unzip xxd; \
    rm -rf /var/lib/apt/lists/*; \
    for t in log2timeline psort; do ln -s "/usr/local/bin/$t" "/usr/local/bin/$t.py"; done; \
    ln -s /usr/bin/regripper /usr/local/bin/rip.pl

# The two catalog EZ Tools the base image lacks: SQLECmd (with its Maps) and
# bstrings. sift-mcp runs an EZ tool as `dotnet <Tool>.dll` from
# /opt/zimmermantools or a folder in it. EZ publishes only its current
# builds, unversioned: these are the .NET builds of 2026-11-20 (SQLECmd) and
# 2026-10-25 (bstrings), checked by hash so that a newer upload fails the
# build instead of changing it.
RUN set -eux; \
    cd /tmp; \
    curl -fsSL -o SQLECmd.zip https://download.ericzimmermanstools.com/net/SQLECmd.zip; \
    curl -fsSL -o bstrings.zip https://download.ericzimmermanstools.com/net/bstrings.zip; \
    printf '%s\n' \
        "5268c883fdc98aefb461792607893280f17960ca6d07d6c229fb52f5f2534b1a  SQLECmd.zip" \
        "001ef4030a223e74a6927459084079050f978baa1a97199c288047b93d225c77  bstrings.zip" | sha256sum -c -; \
    unzip -q -o SQLECmd.zip -d /opt/zimmermantools; \
    unzip -q -o bstrings.zip -d /opt/zimmermantools; \
    rm SQLECmd.zip bstrings.zip; \
    dotnet /opt/zimmermantools/SQLECmd/SQLECmd.dll --help >/dev/null; \
    dotnet /opt/zimmermantools/bstrings.dll --help >/dev/null

# Hayabusa's rules, which `hayabusa` reads from /opt/hayabusa/rules. The base
# image has the binary with an empty rules folder; on SIFT the rules come with
# `hayabusa update-rules`, a clone of hayabusa-rules. This is that repository
# at ffa06d2, its last commit before the analysed commit (2026-10-24).
RUN set -eux; \
    rm -rf /tmp/hr; \
    git init -q /tmp/hr; \
    git -C /tmp/hr remote add origin https://github.com/Yamato-Security/hayabusa-rules.git; \
    git -C /tmp/hr fetch -q --depth 1 origin ffa06d231d71bc7d5f71c948e7a7322562f7827e; \
    git -C /tmp/hr checkout -q --detach FETCH_HEAD; \
    rm -rf /tmp/hr/.git /opt/hayabusa/rules; \
    mv /tmp/hr /opt/hayabusa/rules; \
    test -f /opt/hayabusa/rules/config/channel_abbreviations.txt

COPY servers/sift-mcp/patches/ /tmp/bench-patches/

# The source trees, laid out as setup-sift.sh lays them out
# (~/.vhir/src/{sift-mcp,vhir}), and the install. The trees are given to the
# mulder user, who owns them on SIFT: the forensic-rag index and the triage
# databases live in them and are opened read-write.
RUN set -eux; \
    rm -rf /tmp/src /opt/vhir; \
    git init -q /tmp/src; \
    git -C /tmp/src remote add origin "$REPO"; \
    git -C /tmp/src fetch -q --depth 1 origin "$REF"; \
    git -C /tmp/src checkout -q --detach FETCH_HEAD; \
    for p in $PATCHES; do git -C /tmp/src apply "/tmp/bench-patches/$p"; done; \
    git -C /tmp/src rev-parse HEAD > /tmp/src/.bench-ref; \
    mkdir -p /opt/vhir/src; \
    mv /tmp/src /opt/vhir/src/sift-mcp; \
    git init -q /opt/vhir/src/vhir; \
    git -C /opt/vhir/src/vhir remote add origin "$VHIR_REPO"; \
    git -C /opt/vhir/src/vhir fetch -q --depth 1 origin "$VHIR_REF"; \
    git -C /opt/vhir/src/vhir checkout -q --detach FETCH_HEAD; \
    S=/opt/vhir/src/sift-mcp; L=$S/deps/vhir-cpu.lock; \
    uv venv -q --seed /opt/vhir/venv --python python3; \
    held=$(/opt/vhir/venv/bin/python $S/deps/check-lock.py --installed --lock "$L"); \
    uv pip install -q --no-cache --python /opt/vhir/venv/bin/python -c "$L" -b "$L" --torch-backend cpu $held \
        -e $S/packages/forensic-knowledge -e $S/packages/sift-common -e $S/packages/forensic-mcp \
        -e $S/packages/sift-mcp -e $S/packages/sift-gateway -e /opt/vhir/src/vhir \
        -e $S/packages/case-mcp -e $S/packages/report-mcp -e $S/packages/case-dashboard; \
    uv pip install -q --no-cache --python /opt/vhir/venv/bin/python -c "$L" -b "$L" --torch-backend cpu \
        -e $S/packages/windows-triage -e $S/packages/forensic-rag; \
    uv pip install -q --no-cache --python /opt/vhir/venv/bin/python -c "$L" -b "$L" --torch-backend cpu \
        -e $S/packages/opencti; \
    /opt/vhir/venv/bin/python $S/deps/check-lock.py --strict --lock "$L"; \
    /opt/vhir/venv/bin/python $S/deps/check-lock.py --final --lock "$L"; \
    /opt/vhir/venv/bin/python -c 'import forensic_knowledge, sift_common, forensic_mcp, sift_mcp, sift_gateway, vhir_cli, case_mcp, report_mcp, case_dashboard, windows_triage, rag_mcp, opencti_mcp'

# What setup-sift.sh downloads after installing (its "Post-Install Setup"),
# done here so that nothing is fetched when the server runs:
# - forensic-rag's pre-built index (`python -m rag_mcp.scripts.download_index`,
#   which also commits the examiner store with the embedding model). Its
#   "latest" on the analysed commit's day was rag-index-v2026.03.01.
# - The embedding model it loads, BAAI/bge-base-en-v1.5, into a Hugging Face
#   cache at /opt/hf-cache; launch.py links the server's
#   ~/.cache/huggingface to it, where the model lands on SIFT.
# - windows-triage's databases (`python -m
#   windows_triage.scripts.download_databases`, known_good.db and
#   context.db). The only triage-db release still published is
#   triage-db-v2026.11.12 (the earlier ones were replaced); its schema is
#   checked below by the script's own row checks.
# - With TRIAGE_REGISTRY_DB=1, known_good_registry.db from the same release,
#   checked against its checksums.sha256.
RUN set -eux; \
    S=/opt/vhir/src/sift-mcp; PY=/opt/vhir/venv/bin/python; \
    export HF_HOME=/opt/hf-cache ANONYMIZED_TELEMETRY=False; \
    $PY -m rag_mcp.scripts.download_index --tag "$RAG_INDEX_TAG"; \
    $PY -c 'from sentence_transformers import SentenceTransformer; SentenceTransformer("BAAI/bge-base-en-v1.5")'; \
    $PY -m rag_mcp.status --json --no-check | $PY -c 'import sys, json; n = json.load(sys.stdin).get("document_count", 0); print(n); assert n > 0'; \
    $PY -m windows_triage.scripts.download_databases --dest $S/packages/windows-triage/data --tag "$TRIAGE_DB_TAG"; \
    if [ "$TRIAGE_REGISTRY_DB" = 1 ]; then \
        cd /tmp; \
        base=https://github.com/AppliedIR/sift-mcp/releases/download/$TRIAGE_DB_TAG; \
        curl -fsSL -o checksums.sha256 "$base/checksums.sha256"; \
        curl -fsSL -o known_good_registry.db.zst "$base/known_good_registry.db.zst"; \
        grep ' known_good_registry.db.zst$' checksums.sha256 | sha256sum -c -; \
        $PY -c 'import sys, zstandard; zstandard.ZstdDecompressor().copy_stream(open(sys.argv[1], "rb"), open(sys.argv[2], "wb"))' \
            known_good_registry.db.zst $S/packages/windows-triage/data/known_good_registry.db; \
        rm checksums.sha256 known_good_registry.db.zst; \
    fi; \
    chown -R mulder:mulder /opt/vhir /opt/hf-cache

# The signing folders setup-sift.sh creates with sudo (its "passwords/: ...;
# keys/: ...; ledger/: ..." step): keys/ (each examiner's wrapped signing key)
# and ledger/ (the signed approval chains and their case locks), the examiner
# OS user's, mode 700. Without ledger/, record_finding fails with "the case
# lock directory /var/lib/vhir/ledger/ is missing or not writable ...
# Nothing was recorded."
RUN install -d -o mulder -g mulder -m 700 /var/lib/vhir/ledger /var/lib/vhir/keys

COPY servers/sift-mcp/launch.py /opt/sift-mcp-bench/launch.py
COPY runner/ /opt/bench-runner/
ENV PYTHONPATH=/opt/bench-runner
# Back to the base image's working directory.
WORKDIR /mulder-investigation
