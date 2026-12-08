Based on my analysis of auth.log extracted from web01.img:

**No**

There were no successful SSH logins on March 14. The auth.log file contains exclusively CRON session entries for that date. I confirmed this by searching for:
- "Accepted" (SSH success marker) — not found
- "Failed" (SSH failure marker) — not found  
- IP addresses — not found
- SSH daemon ("sshd") entries — not found
- "session opened" (login indicator) — not found

**No account and no source IP to report** because no SSH login activity occurred on March 14, 2026.
