## Findings

**Yes, the password guessing from 203.0.113.77 succeeded. The compromised account is `deploy` (uid=1002).**

### Evidence from `auth.log`

**Phase 1 — Brute-force spray (00:02:13 – 00:17:11)**

The attacker cycled through 8 common usernames in a repeating loop — `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` — producing roughly 300 failed attempts over ~15 minutes. Every one of these logged as:

> `Failed password for invalid user <name> from 203.0.113.77`

The phrase **"invalid user"** means none of those 8 accounts exist on the system. Source ports incremented sequentially from 40000 to 40299, consistent with an automated tool.

**Phase 2 — Successful login (00:17:15)**

Immediately after the brute-force stopped, two log entries appear:

```
Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
```

This records a successful password-based SSH login to the **`deploy`** account from the same attacker IP. The source port jumped to 43001 and the sshd PID jumped to 3241 (from the 2200s range), indicating the attacker opened a new connection — likely after switching from the spray tool to a targeted login with valid credentials.

### Conclusion

The evidence supports the conclusion that:

1. The attacker at 203.0.113.77 first sprayed non-existent usernames (a noisy, unsuccessful phase).
2. The attacker then **successfully authenticated** via SSH password to the **`deploy`** account at 00:17:15 on 2025-11-21.
3. No other source of the `deploy` login is visible — it came from the same IP, seconds after the spray ended, making it part of the same campaign.

### What cannot be confirmed from this artifact alone

- **How the attacker obtained the `deploy` credential.** The username `deploy` never appears in the failed-login spray, so it was not discovered by guessing from the same wordlist. The attacker may have known the username from prior reconnaissance (e.g., OSINT, a leaked credential database, or an earlier breach) and tried it after the spray failed.
- **What the attacker did after login.** Only `auth.log` was preserved on this image; there is no shell history, process log, or other artifact to show post-authentication activity.
