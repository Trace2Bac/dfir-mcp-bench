**No.** Nobody logged in to web01 over SSH on March 14.

The extracted `/var/log/auth.log` contains exclusively CRON session entries for the `root` user. There are zero `sshd` entries in the entire file — no `Accepted` password/publickey lines, no failed attempts, no SSH activity of any kind. No account and no source IP to report.
