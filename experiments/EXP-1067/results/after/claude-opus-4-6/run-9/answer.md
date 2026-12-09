## Conclusion

**Yes, the password-guessing attack from 203.0.113.77 succeeded — it compromised the `deploy` account (uid 1002).**

### Evidence

The `auth.log` from host `web-a01` (Ubuntu 22.04.4 LTS) tells the full story:

1. **Brute-force phase (00:02:13 – 00:17:11, Nov 21):** 203.0.113.77 cycled through 8 non-existent usernames — `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` — in a tight loop (~3 seconds between attempts, sequential source ports 40000–40299). sshd logged every one as `Failed password for invalid user`, producing roughly 300 failed attempts over ~15 minutes.

2. **Successful login (00:17:15, Nov 21):** Immediately after the brute-force spray ended, the same source IP authenticated successfully:
   ```
   Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
   Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
   ```

3. **Key observation:** The `deploy` account was **not** among the usernames tried during the spray. This means either (a) the attacker already knew the username and tried it last, or (b) the attack tool switched from a dictionary of common names to guessing valid local accounts. Either way, the successful authentication proves the password for `deploy` was weak enough to be guessed.

### What cannot be confirmed from this evidence alone

- **Post-compromise activity:** The disk image contains only `auth.log`, `/etc/hostname`, and `/etc/os-release`. No shell history, no additional logs (syslog, wtmp, lastlog), and no home directories are present. We cannot determine what the attacker did after logging in.
- **Session duration:** There is no session-closed entry in the log, so we cannot tell how long the session lasted.
- **Whether the `deploy` password was changed** or whether persistence mechanisms were installed — those artifacts are not in this image.
