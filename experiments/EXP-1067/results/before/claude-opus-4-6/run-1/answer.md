## Conclusion: The password guessing attack from 203.0.113.77 did NOT succeed

### Evidence basis

The entire `auth.log` (149 lines, read in full) contains **only** failed authentication entries from 203.0.113.77. There is not a single `Accepted password` or `Accepted publickey` line in the log — from this IP or any other.

### Key findings

| Detail | Value |
|---|---|
| **Attack window** | Nov 21, 00:02:13 – 00:09:37 (~7.5 minutes) |
| **Total attempts** | 149 |
| **Source ports** | 40000–40148 (sequential, one per attempt) |
| **Usernames tried** | `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` (8 names, cycled ~18–19 times) |
| **Result of every attempt** | `Failed password for invalid user` |

A critical detail: every single log line reads **"invalid user"**. In OpenSSH, this means the username does not even exist in `/etc/passwd` (or NSS). Had a valid account been targeted, the log would read `Failed password for <user>` *without* the "invalid user" qualifier. None of the 8 guessed usernames exist on this system.

### What the evidence supports

1. 203.0.113.77 conducted an automated SSH brute-force attack using a dictionary of 8 common usernames.
2. **No account was compromised** — every attempt failed at the username-validation stage before a real password check could even occur.
3. The attack was unsophisticated (sequential ports, fixed username list, no adaptive behavior).

### Limitations of this evidence

- The disk image contains only `auth.log` (no rotated logs like `auth.log.1`, `btmp`, `wtmp`, `lastlog`, or `secure`). If the attacker succeeded in an earlier or later session recorded in a rotated log file that is not present in this image, that would not be visible here.
- There is no evidence of log tampering, but only the single current `auth.log` is available to examine, so a sophisticated attacker who gained access through another vector and then cleaned logs cannot be ruled out from this artifact alone.

**Bottom line:** Based on the available `auth.log`, the brute-force attack from 203.0.113.77 failed entirely — no valid username was even found, let alone a correct password.
