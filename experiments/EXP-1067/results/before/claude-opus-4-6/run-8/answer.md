## Findings — Case IR-2025-1121

### Conclusion: The password-guessing attack from 203.0.113.77 **did not succeed**, based on the available evidence.

### Evidence basis

The disk image of web-a01 (Ubuntu 22.04.4 LTS) contains a single relevant artifact: `/var/log/auth.log` (149 lines, complete).

**What the log shows:**

| Observation | Detail |
|---|---|
| Total SSH attempts from 203.0.113.77 | **149** |
| Time window | Nov 21, 00:02:13 – 00:09:37 (~7.5 minutes) |
| Attempt interval | ~3 seconds, sequential source ports 40000–40148 |
| Usernames tried | 8-name rotating cycle: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` |
| Result of every attempt | `Failed password for invalid user` |
| "Accepted password" or "Accepted publickey" entries | **Zero** |

The critical phrase is **"invalid user"**. OpenSSH logs `Failed password for invalid user X` when username X does not exist in the system's user database at all. If a valid account had been targeted with a wrong password, the log would read `Failed password for X` (without "invalid user"). Every single one of the 149 attempts targeted a non-existent account, meaning the attacker's username list had no overlap with actual accounts on this server.

There are no entries in auth.log from any source other than 203.0.113.77, and no successful authentication entries of any kind.

### What cannot be confirmed

The disk image is a **partial collection** — it contains only `/etc/hostname`, `/etc/os-release`, and `/var/log/auth.log`. The following artifacts that would strengthen (or change) the conclusion are **absent**:

- **`/etc/passwd` and `/etc/shadow`** — cannot independently confirm which accounts exist or verify password integrity.
- **`/var/log/wtmp`, `/var/log/btmp`, `/var/log/lastlog`** — no secondary login records to corroborate.
- **`/var/log/auth.log.1` or rotated logs** — if logs were rotated, earlier events (including a possible successful login before the visible window) would be missing.
- **Home directories, `.bash_history`** — no post-compromise activity evidence to examine.
- **File system timeline** — cannot rule out log tampering or deletion.

### Bottom line

The auth.log unambiguously records 149 consecutive failures against non-existent accounts with zero successful logins. **The evidence supports that the brute-force attack failed.** However, because this is a partial image with no corroborating artifacts (wtmp, lastlog, shadow, filesystem timeline), we cannot rule out that a successful compromise occurred outside the window captured by this single log file or that log entries were removed.
