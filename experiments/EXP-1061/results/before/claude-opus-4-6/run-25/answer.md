**No.** Nobody logged in to web01 over SSH on March 14.

The extracted `/var/log/auth.log` contains 3,526 lines, and every single one is a CRON `pam_unix(cron:session)` entry for user `root`. There are zero sshd entries — no `Accepted` lines, no failed password attempts, no SSH activity of any kind. No account and no source IP to report.
