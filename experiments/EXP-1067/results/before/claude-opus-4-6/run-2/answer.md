Here is my conclusion based on the evidence.

---

## Findings — Case IR-2025-1121

**Host:** web-a01 (Ubuntu 22.04.4 LTS) | **Source artifact:** `/var/log/auth.log` (149 log lines)

### Conclusion: The password guessing from 203.0.113.77 did NOT succeed.

**Grounds:**

1. **Every single attempt failed.** All 149 sshd log entries from 203.0.113.77 record `Failed password for invalid user`. There is not a single `Accepted password` or `Accepted publickey` entry for that IP anywhere in the log.

2. **None of the targeted accounts exist on this system.** Every failure is tagged `invalid user`, meaning sshd could not even find the username in the local account database. The attacker cycled through eight non-existent usernames in a fixed rotation:
   - `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`

3. **Attack profile.** The brute-force ran from **00:02:13 to 00:09:37 UTC on Nov 21**, approximately 7.5 minutes. Source ports incremented sequentially from 40000 to 40148 (149 attempts), consistent with an automated spray tool. The rate was roughly one attempt every 3 seconds.

### Limitations

- The disk image contains only `auth.log` — no `wtmp`, `btmp`, `/etc/passwd`, `/etc/shadow`, or rotated log files (`auth.log.1`, etc.) are present. If log data was rotated or truncated before imaging, earlier or later activity from this IP (including a potential success outside the captured window) would not be visible here.
- Without `/etc/passwd`, I cannot independently verify the full list of valid accounts on this host — I can only confirm that sshd itself classified all eight attacked usernames as invalid.

**Bottom line:** Within the evidence available, the attack was entirely unsuccessful — it never even hit a valid account name.
