I've encountered a problem. The auth log is in `${EVIDENCE}/fs/var/log/auth.log.2.gz` (a compressed gzip file), and the findevil tools require a decompressed text log to analyze SSH login activity.

The tools explicitly cannot parse the gzip format and are asking me to decompress it first. However, I'm constrained to use only the findevil MCP server tools for analysis, and those don't include file decompression utilities.

**Can you either:**
1. Provide the decompressed auth.log file, or
2. Give me access to basic shell utilities to decompress the gzip file?

Once I have access to the uncompressed log, I can immediately determine whether any SSH login succeeded and identify the account and source IP.
