**No.** Based on the recoverable portion of `/var/log/auth.log`, no one logged in to web01 over SSH on March 14.

**Details:**
- The auth.log was extracted via `icat` from the Ext2 filesystem image (inode 16).
- The recoverable portion spans **Mar 14 01:00:00 – 01:58:45** and contains exclusively CRON `pam_unix(cron:session)` session-close entries for user `root`.
- Searches for `Accepted`, `sshd`, `publickey`, `password`, `session opened`, and other SSH-related keywords returned **zero matches** — both in the auth.log content and across raw strings in the entire disk image.

**Caveat:** The disk image is partial (blocks 0–599 of 0–4095), and approximately 42 KB of auth.log beyond block 600 could not be recovered. SSH login records could exist in that missing portion, so this finding is based on incomplete evidence.
