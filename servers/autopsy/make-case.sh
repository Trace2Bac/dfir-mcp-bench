#!/bin/sh
# Makes an Autopsy case database DB from the disk image IMAGE, as Autopsy's
# add-image task does (see bench/.../BenchMakeCase.java), for PoC fixtures.
# Usage: make-case.sh DB IMAGE [TIMEZONE]
exec java -Djava.awt.headless=true -cp '/opt/autopsy-bench/classes:/opt/autopsy-bench/lib/*' \
    org.sleuthkit.autopsy.mcp.BenchMakeCase "$@"
