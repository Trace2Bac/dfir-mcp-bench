The disk image contains only `/etc` (hostname, os-release) and `/var/log` (auth.log). No `wtmp`, `lastlog`, home directories, or other corroborating artifacts are present. Here is my analysis.

---

## Findings — Case IR-2025-1121

### Conclusion: The password guessing attack from 203.0.113.77 **did not succeed**.

### Evidence basis

The sole relevant artifact is `/var/log/auth.log` (149 lines, 32.4 KB). It records SSH activity on host **web-a01** (Ubuntu 22.04.4 LTS) on **Nov 21, 2025**, from **00:02:13** through **00:09:37**.

**What the log shows:**

| Observation | Detail |
|---|---|
| Total attempts | 149 failed password entries, all from 203.0.113.77 (source ports 40000–40148) |
| Attack pattern | Automated, cyclic spray through 8 usernames: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support` — repeating in fixed order at ~3-second intervals |
| Critical keyword | Every single entry reads **"Failed password for invalid user"** |
| Successful logins | **None.** There is no `Accepted password`, `session opened`, or any other success indicator anywhere in the log |

### Why "invalid user" matters

When sshd logs `Failed password for invalid user <name>`, it means the username **does not exist** in `/etc/passwd` on that system at all. The authentication was rejected before a real password check ever occurred. Compare this to `Failed password for <name>` (without "invalid user"), which would mean the account exists but the wrong password was supplied. Here, **none of the 8 usernames tried by the attacker existed on web-a01**, so none of the 149 attempts could have succeeded regardless of what password was guessed.

### Limitations

- **auth.log is the only log file on this image.** There is no `wtmp`, `lastlog`, `secure`, `/home/*/.bash_history`, or syslog to independently corroborate. If log rotation removed earlier or later entries, activity outside the 00:02–00:09 window would not be visible here.
- **No `/etc/passwd` or `/etc/shadow` is present** in the image, so I cannot independently verify which accounts actually exist on the system — though sshd's own "invalid user" classification is authoritative for the moment each attempt was logged.
- The image appears to be a **partial extraction** (only `/etc` and `/var/log`), not a full filesystem. Post-compromise artifacts (new files, cron jobs, processes) cannot be checked.

### Bottom line

Based on the available evidence, the SSH brute-force attack from 203.0.113.77 **failed completely**. The attacker's wordlist targeted eight common default usernames, none of which existed on web-a01. No successful authentication from that IP address is recorded.
