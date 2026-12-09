## Conclusion: The Password Guessing Succeeded — Account `deploy` Was Compromised

The `auth.log` from web-a01 provides clear and sufficient evidence.

### The Attack (lines 1–300)

From **00:02:13 to 00:17:11** on Nov 21, source IP **203.0.113.77** conducted an automated SSH password-guessing attack — 300 failed attempts cycling through eight usernames that do not exist on the system: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`. Every attempt was logged as:

> `Failed password for invalid user <name> from 203.0.113.77`

The cadence was mechanical (~3 seconds between attempts, sequential source ports 40000–40299), consistent with an automated tool.

### The Successful Login (lines 301–302)

Immediately after the last failure, the log records:

```
Nov 21 00:17:15  sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
Nov 21 00:17:15  sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
```

Key details:
- **Same source IP** (203.0.113.77) — this is the attacker, not a coincidental legitimate login.
- **Different source port** (43001 vs. the 40000-series used during guessing) and a **new PID** (3241 vs. 2200–2299 range) — the attacker opened a fresh connection once a valid credential was found.
- The account **`deploy` (uid=1002)** is a *valid* local account (note the absence of "invalid user"), unlike all previous attempts.
- **`Accepted password`** — sshd confirmed the password matched.
- **`session opened`** — the login completed; the attacker had an interactive shell.

### Assessment

The evidence supports the conclusion that 203.0.113.77 **successfully compromised the `deploy` account via SSH password authentication** at 00:17:15 UTC on 2025-11-21. The attack progressed from dictionary guessing against non-existent accounts to a successful authentication against a valid account, all from the same source IP in a single continuous campaign. There are no entries in the log after the session-open line, so this `auth.log` does not show what happened *after* login — post-compromise activity would need to be investigated through other artifacts (bash history, process logs, etc.), which are not present in this image.
