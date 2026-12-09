## Conclusion

**The evidence supports the conclusion that the password guessing attack from 203.0.113.77 did NOT succeed for any account.**

### Grounds

The sole authentication log on this image (`/var/log/auth.log`, 149 lines) contains **only** `Failed password` entries from 203.0.113.77. The key observations are:

1. **Every attempt was against a non-existent account.** Every line reads `Failed password for invalid user …` — the phrase "invalid user" means sshd looked up the username and it did not exist in `/etc/passwd` (or equivalent NSS source). The attacker cycled through eight common usernames — `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` — none of which were valid on this system.

2. **There is no `Accepted password` or `Accepted publickey` entry anywhere in the log.** A successful SSH login would generate an `Accepted password for <user> from 203.0.113.77 …` line. No such line exists.

3. **There is no session-opened entry for any of these users.** A successful authentication would also produce a `pam_unix(sshd:session): session opened for user …` line. None appears.

4. **The attack ran from 00:02:13 to at least 00:09:37 on Nov 21**, making roughly 149 attempts at ~3-second intervals across incrementing source ports (40000–40148), consistent with an automated brute-force tool. It then stopped (or the log ends), with no change in outcome.

### What cannot be confirmed from this evidence alone

- **Whether `auth.log` is complete.** The image contains only one `auth.log` file and no rotated logs (`auth.log.1`, etc.), no `wtmp`/`btmp`, no `lastlog`, no `/etc/passwd` or `/etc/shadow`, and no home directories. If the attack continued beyond what this log captures, or if log entries were deleted, a successful login could have occurred outside the surviving evidence. However, there is **no positive indicator** of success in the available data.

**Bottom line:** Based on the available `auth.log`, the brute-force attack from 203.0.113.77 failed — every one of the 149 recorded attempts was rejected because the targeted usernames did not exist on web-a01.
