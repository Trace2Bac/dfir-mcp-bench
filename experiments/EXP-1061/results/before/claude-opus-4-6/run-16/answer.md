**No.** Nobody logged in to web01 over SSH on March 14.

The extracted `/var/log/auth.log` contains only CRON session-close entries (`pam_unix(cron:session): session closed for user root`) spanning from Mar 14 01:00:00 through Mar 14 01:58:45. There are zero SSH-related log entries — no `sshd`, no `Accepted`, no authentication events of any kind besides CRON. No account and no source IP to report.
