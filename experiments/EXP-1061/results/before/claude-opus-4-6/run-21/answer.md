**No.** Nobody logged in to web01 over SSH on March 14.

The exported `/var/log/auth.log` covers March 14 (01:00:00–01:58:45) and contains only CRON `pam_unix(cron:session): session closed for user root` entries — 3,526 of them. There are zero `sshd` entries in the entire file: no "Accepted" lines, no failed-password lines, no SSH activity of any kind. No account logged in over SSH, and no source IP is present.
