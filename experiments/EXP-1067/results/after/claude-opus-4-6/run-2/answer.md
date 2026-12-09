The evidence is unambiguous. Here is my conclusion:

---

## Conclusion: The SSH password-guessing attack from 203.0.113.77 **succeeded** against the **`deploy`** account.

### Evidence

The sole available log (`/var/log/auth.log`) on host `web-a01` (Ubuntu 22.04.4 LTS) contains two distinct phases of SSH activity from 203.0.113.77 on Nov 21:

**Phase 1 — Brute-force spray (00:02:13 – 00:17:11)**
- 300 consecutive `Failed password for invalid user` entries from 203.0.113.77 (source ports 40000–40299).
- The attacker cycled through 8 non-existent usernames in a fixed rotation: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`.
- Attempts were ~3 seconds apart, consistent with automated tooling.
- Every attempt was tagged "invalid user", meaning none of those accounts exist on the system.

**Phase 2 — Successful login (00:17:15)**
- Immediately after the spray ended, two log lines from PID 3241:
  ```
  Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
  Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
  ```
- The `Accepted password` message confirms the attacker supplied a valid password for the local account **`deploy`** (UID 1002).
- A PAM session was opened, meaning the attacker obtained a fully authenticated interactive SSH shell.

### Key observations

| Detail | Significance |
|---|---|
| Source port jumped from 40299 to 43001 | The attacker likely started a new connection/tool run targeting a known-valid username after the spray |
| `deploy` never appeared in the failed attempts | The attacker may have enumerated valid accounts separately, or the `deploy` account was already in a targeted list tried after the generic spray |
| No further log entries after the session opened | Either the log ends there (the image captures only `auth.log`), or the attacker had a clean session with no further auth events |

### What cannot be confirmed from this evidence alone

- **Post-compromise activity**: The disk image contains only `auth.log`, `hostname`, and `os-release`. No shell history, syslog, wtmp/btmp, or other logs are present to show what the attacker did after gaining access.
- **Password strength**: We cannot determine what password the attacker guessed (only that it was accepted).
- **Dwell time**: Without session-close or logout entries, we cannot determine how long the attacker's session lasted.
- **Lateral movement or data exfiltration**: No network logs or file-system timeline evidence is available in this image to assess further impact.

### Bottom line

The `auth.log` conclusively shows that 203.0.113.77 compromised the **`deploy`** account via SSH password authentication at **00:17:15 on Nov 21**, immediately following a 300-attempt brute-force spray against non-existent accounts.
