I now have the complete picture from the available evidence. Here is my analysis:

---

## Findings — Case IR-2025-1121

**System:** web-a01, Ubuntu 22.04.4 LTS

### Conclusion: The password guessing from 203.0.113.77 did NOT succeed.

### Evidence

The sole log source available — `/var/log/auth.log` — contains **149 entries**, all from **Nov 21, 00:02:13 through 00:09:37**. Every single entry records the same outcome:

> `Failed password for invalid user <username> from 203.0.113.77`

Key observations:

1. **Every attempt failed.** There is no `Accepted password`, no `session opened`, and no other sshd message (e.g., `pam_unix … session opened`) from 203.0.113.77 anywhere in the log.

2. **Every username was "invalid user."** The sshd `invalid user` label means the username does not exist in the system's authentication database. The attacker cycled through 8 usernames in a fixed rotation — `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` — none of which are real accounts on this host.

3. **The attack was automated.** Source ports increment sequentially (40000–40148), one attempt every ~3 seconds, with the same 8-username wordlist repeating 18+ full cycles. This is a classic credential-stuffing / brute-force pattern from an automated tool.

4. **No log gaps or tampering indicators.** Timestamps are contiguous and sequential; PID numbers increment normally (2200–2249). There is no sign of log truncation or deletion that would hide a successful login.

### What cannot be confirmed

- **Whether the attack continued beyond 00:09:37.** The log file ends there. If `auth.log` was rotated or the image was collected mid-event, later successful logins would not appear in this artifact. No rotated logs (`auth.log.1`, etc.), `wtmp`, `btmp`, or `lastlog` files were preserved in this image.
- **Whether the system accounts list is complete.** `/etc/passwd` and `/etc/shadow` are absent from the image, so I cannot independently verify which accounts exist — though sshd's own `invalid user` designation is authoritative for the moment each attempt was logged.
- **Post-compromise activity from other vectors.** Only `/var/log/auth.log` was collected. If the attacker gained access through a different service (e.g., web application exploit) or at a later time, this limited image would not capture it.

### Bottom line

Based on the available `auth.log`, **all 149 SSH login attempts from 203.0.113.77 failed against non-existent accounts**. The evidence supports the conclusion that the brute-force attack was unsuccessful during the recorded window. However, the absence of rotated logs, `wtmp`/`btmp`, and `/etc/shadow` means a definitive all-clear cannot be issued — only that the preserved log shows no success.
