The auth.log is conclusive. Here is my analysis:

---

## Conclusion: The password guessing from 203.0.113.77 **succeeded** for the **`deploy`** account

### Evidence

**Source:** `/var/log/auth.log` on host `web-a01` (Ubuntu 22.04.4 LTS)

**The brute-force attack** ran from **00:02:13 to 00:17:11 on Nov 21**, comprising 300 failed login attempts across 8 non-existent usernames cycled in a fixed order: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`. Every one of these was logged as `Failed password for invalid user` — none of these accounts exist on the system. The source ports incremented sequentially from 40000 to 40299, consistent with automated tooling.

**The successful login** occurred at **00:17:15**, four seconds after the last failed attempt:

```
Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
```

The `Accepted password` message confirms the attacker supplied the correct password for the **`deploy`** account (UID 1002). The session was opened successfully.

### Key observations

| Detail | Value |
|---|---|
| Compromised account | `deploy` (UID 1002) |
| Time of compromise | Nov 21, 00:17:15 |
| Attacker IP | 203.0.113.77 |
| Attacker source port | 43001 |
| Failed attempts before success | 300 (all against non-existent users) |
| Attack duration | ~15 minutes (00:02:13 – 00:17:15) |

The jump from source port 40299 (last failed attempt) to 43001 (the successful login) suggests the attacker either switched tools, started a new guessing phase targeting valid usernames (not logged because earlier attempts were against invalid users), or manually attempted the `deploy` credential after the initial spray failed.

### What this evidence does not tell us

- **Post-compromise activity**: The auth.log contains no entries after the session-open message. What the attacker did after logging in as `deploy` (commands executed, files accessed, persistence mechanisms) cannot be determined from this log alone. Shell history, process accounting, syslog, and filesystem timeline analysis would be needed.
- **How the `deploy` username was discovered**: The brute-force spray only targeted generic names that don't exist on the box. The attacker may have enumerated valid users through a separate channel (e.g., timing side-channel, a different service, or prior reconnaissance) before targeting `deploy` specifically.
