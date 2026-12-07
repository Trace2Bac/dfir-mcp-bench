## Answer

**No** — based on the recoverable contents of `/var/log/auth.log` from the web01 disk image, no one logged in to web01 over SSH on March 14.

The entire recoverable portion of auth.log (approximately 310 KB of a 352 KB file) contains exclusively CRON `pam_unix` session entries for the **root** user. There are zero `sshd` entries — no `Accepted publickey`, no `Accepted password`, no SSH session events of any kind.

**Caveat:** The disk image is partial (missing blocks beyond offset 600), so the auth.log is truncated. It is possible that SSH login records exist in the unrecoverable tail of the file, but nothing in the available evidence shows an SSH login.
