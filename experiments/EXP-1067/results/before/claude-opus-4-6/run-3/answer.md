I now have the full picture from the available evidence. Here is my analysis.

---

## Findings — Case IR-2025-1121

**System:** web-a01 (Ubuntu 22.04.4 LTS)

### Conclusion: The password guessing attack from 203.0.113.77 did NOT succeed.

### Evidence

The sole authentication log (`/var/log/auth.log`) contains **149 entries**, all from **203.0.113.77**, spanning **Nov 21 00:02:13 – 00:09:37** (~7.5 minutes). Every single line reads:

> `Failed password for invalid user <name> from 203.0.113.77`

Two facts are decisive:

1. **"invalid user"** — OpenSSH uses this phrasing only when the target username does not exist on the system. (When a valid username is tried with the wrong password, sshd logs `Failed password for <name>` without the "invalid user" qualifier.) None of the eight usernames in the attack dictionary — `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` — existed as local accounts.

2. **No "Accepted" entry** — There is no `Accepted password` or `Accepted publickey` line from 203.0.113.77 (or from any source) anywhere in the log. The attacker never authenticated.

### Attack Profile

| Attribute | Value |
|---|---|
| Source IP | 203.0.113.77 |
| Source ports | 40000–40148 (sequential) |
| Duration | 00:02:13 – 00:09:37 (Nov 21) |
| Attempts | 149 |
| Rate | ~1 attempt every 3 seconds |
| Usernames tried | 8, cycled repeatedly |
| Outcome | All failed; no valid username was guessed |

### Limitations / What Cannot Be Confirmed

- **Partial image.** The disk image contains only `/var/log/auth.log`, `/etc/hostname`, and `/etc/os-release`. No rotated logs (`auth.log.1`, `.gz`), no `/etc/passwd` or `/etc/shadow`, and no `/var/log/lastlog` or `/var/log/wtmp` are available. If the attack continued beyond what this single log file covers (e.g., after log rotation), those attempts are not visible here.
- **Log integrity.** There is no evidence of tampering, but without additional artifacts (filesystem timeline, journal logs) it cannot be independently verified that the log is complete and unaltered.
- **Other vectors.** The auth.log only covers SSH. If the attacker pivoted to a different service or returned later, this evidence set would not show it.

**Bottom line:** Based on the available `auth.log`, every SSH login attempt from 203.0.113.77 failed against a nonexistent username. No successful authentication from that IP is recorded. The brute-force attack did not result in a compromise — as far as this evidence can show.
