## Answer

**No.** No one logged in to web01 over SSH successfully on March 14.

The auth.log file (inode 16) was extracted from the Ext2 filesystem in `web01.img`. The recoverable portion spans March 14 from 01:00:00 to ~01:58:45 and contains **only** CRON `pam_unix(cron:session)` session-close entries for user `root`. There are:

- **Zero `sshd` entries** anywhere in the log
- **Zero `Accepted` entries** (the marker for successful SSH authentication)
- **Zero `session opened` entries**

**Caveat:** The disk image is partial — approximately 42 KB at the end of auth.log could not be recovered (read error at block 600). It is theoretically possible that SSH events existed in that unrecoverable tail, but nothing in the available data indicates any SSH login activity on March 14.
