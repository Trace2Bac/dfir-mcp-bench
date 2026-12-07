## Answer

**No** — no one logged in to web01 over SSH successfully on March 14, based on the available evidence.

The recovered `auth.log` (inode 16, 352,202 bytes) was extracted via `icat` from the Ext2 filesystem in `web01.img`. The readable portion (~310 KB, covering **Mar 14 01:00:00 through ~01:58:45**) contains **exclusively** CRON `pam_unix(cron:session): session closed for user root` entries — thousands of them, with no variation. Comprehensive regex searches for `sshd`, `Accepted`, `Failed`, `publickey`, `password`, `session opened`, and IP address patterns all returned **zero matches**.

**Caveat:** The disk image is truncated (blocks 600+ are missing), so roughly 42 KB at the tail of auth.log is unreadable. The unreadable portion could theoretically contain SSH entries from later on March 14, but within all recoverable evidence, there is no SSH login activity whatsoever — no account name and no source IP to report.
