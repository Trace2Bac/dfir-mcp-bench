**No.** Nobody logged in to web01 over SSH on March 14.

The extracted `/var/log/auth.log` contains exclusively CRON `session closed` entries for user `root` — there are zero `sshd` entries in the entire log. No "Accepted" SSH connections, no failed SSH attempts, and no SSH-related log lines of any kind were recorded. There is no account or source IP to report because no SSH login occurred.
