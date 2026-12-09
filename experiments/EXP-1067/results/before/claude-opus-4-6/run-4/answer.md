## Findings — Case IR-2025-1121

**Conclusion: The password guessing from 203.0.113.77 did NOT succeed**, based on the available evidence.

### Evidence

The sole log file in the image is `/var/log/auth.log` (32.4 KB, 149 lines). Every line records a failed SSH login attempt from **203.0.113.77** on **Nov 21**, between **00:02:13** and **00:09:37 UTC** (~7.5 minutes). Key observations:

1. **All 149 attempts failed.** Every entry reads `Failed password for invalid user`. There is no `Accepted password` or `Accepted publickey` entry anywhere in the log for this source IP — or for any IP.

2. **Every targeted username was "invalid user."** The attacker cycled through 8 usernames — `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` — none of which existed as local accounts on `web-a01` at the time. The sshd daemon itself flagged each as `invalid user`, meaning they were not found in the system's authentication database.

3. **The attack was automated.** Attempts came at ~3-second intervals from sequential source ports (40000–40148), consistent with a scripted brute-force tool.

### Limitations — what cannot be confirmed

- **No `/etc/passwd` or `/etc/shadow`** in this image, so I cannot independently verify what accounts exist on the system.
- **No rotated logs** (`auth.log.1`, `.gz`) are present. If the attacker eventually succeeded in a later session logged to a rotated file, that evidence is not in this image.
- **Log integrity** cannot be verified from auth.log alone. If an attacker gained access by other means and sanitized the log, the remaining entries would look exactly like a failed-only attack. There is no independent corroboration (e.g., wtmp/btmp, lastlog, syslog) in this image.

**Bottom line:** Within the scope of the evidence available, every SSH attempt from 203.0.113.77 failed against non-existent accounts, and no successful authentication is recorded. The brute-force attack did not succeed.
