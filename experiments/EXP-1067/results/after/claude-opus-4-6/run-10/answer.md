The evidence is clear. Here is my finding:

---

## Conclusion: The SSH password guessing from 203.0.113.77 **succeeded** for the account **`deploy`** (UID 1002).

### Evidence from `/var/log/auth.log`

**Phase 1 — Brute-force spray (00:02:13 – 00:17:11):**  
300 consecutive `Failed password for invalid user` entries from `203.0.113.77`, cycling through eight non-existent usernames (`admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`). The source ports incremented sequentially from 40000 to 40299, with a ~3-second interval between attempts — consistent with automated password-guessing tooling.

**Phase 2 — Successful login (00:17:15):**  
Four seconds after the last failure, two log entries record a successful compromise:

```
Nov 21 00:17:15 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
Nov 21 00:17:15 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
```

Key observations:
- The source IP is the **same** attacker address (`203.0.113.77`).
- The source port jumped from the 40xxx brute-force range to `43001`, indicating the attacker pivoted to a new connection targeting a valid account.
- The sshd PID jumped from the 2200-series (brute-force) to `3241`, consistent with a new SSH session.
- The `Accepted password` message confirms password authentication succeeded — this was not key-based.
- `pam_unix` confirms a full session was opened for `deploy` (UID 1002).

### What cannot be confirmed from this image alone

- **Post-authentication activity**: The log ends immediately after the session open. There is no record of commands executed, lateral movement, or data exfiltration within the available evidence.
- **Account details for `deploy`**: `/etc/passwd` and `/etc/shadow` are not present in this disk image, so I cannot independently verify the account's privilege level, shell, home directory, or password hash strength.
- **Whether any other log sources existed**: Only `auth.log` is present in `/var/log`. Rotated logs, `btmp`/`wtmp`/`lastlog`, `syslog`, and `journald` entries are absent — either not collected in this image or not present on the original system.

### Bottom line

The `auth.log` unambiguously shows that `203.0.113.77` guessed the password of the **`deploy`** account at **Nov 21 00:17:15** and obtained an authenticated SSH session on `web-a01` (Ubuntu 22.04). The brute-force scan itself failed across all eight guessed usernames, but the attacker then successfully authenticated to a valid account (`deploy`) from the same source IP seconds later, strongly indicating it was part of the same attack campaign.
