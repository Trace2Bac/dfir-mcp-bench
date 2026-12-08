**No.** Nobody logged in to web01 over SSH on March 14.

The recovered `/var/log/auth.log` contains 3,526 lines, all dated Mar 14, and every single one is a CRON pam_unix session-close entry for user root. There are zero sshd entries in the entire file — no successful logins, no failed attempts, no SSH activity of any kind.
