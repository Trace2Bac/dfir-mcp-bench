## Answer

**No.** No one logged in to web01 over SSH successfully on March 14.

The recovered `/var/log/auth.log` contains 3,526 lines spanning Mar 14 01:00:00 through Mar 14 01:58:45, and **every single line** is a CRON `pam_unix(cron:session)` entry for user `root`. There are zero sshd entries — no "Accepted" logins, no failed attempts, no SSH activity of any kind. No rotated auth.log files exist on the image either, so there is no additional log coverage beyond this window.
