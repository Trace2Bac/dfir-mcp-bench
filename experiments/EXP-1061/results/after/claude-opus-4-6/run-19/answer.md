## Answer

**No.** Nobody logged in to web01 over SSH on March 14.

The `/var/log/auth.log` extracted from `web01.img` (inode 16, via `icat`) contains entries spanning Mar 14 01:00:00 through ~01:58:45. Every single line is a CRON `pam_unix(cron:session): session closed for user root` entry. There are **zero** SSH-related log entries — no `sshd`, no `Accepted`, no login attempts of any kind.

A raw string search (`srch_strings`) of the entire disk image also found no SSH-related strings anywhere, confirming this is not an extraction artifact.

**Caveat:** The image is partial (truncated at block 600 of 4096), so auth.log data after approximately 01:58 on March 14 is unrecoverable from this image. If SSH activity occurred later that day, it would not be present in this evidence.
