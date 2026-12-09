Perfect! I found the critical evidence. The auth.log reveals the outcome of the attack.

## Findings

**The SSH password guessing attack succeeded for the `deploy` account.**

**Evidence:**

The auth.log contains:

1. **Failed attempts** (00:02:13 onwards): Approximately 300 failed password guesses from 203.0.113.77 targeting non-existent user accounts (admin, test, oracle, ubuntu, guest, postgres, ftpuser, support). All logged as "Failed password for invalid user."

2. **Successful compromise** (00:17:15): 
   ```
   Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
   Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
   ```

The attacker successfully authenticated as the **`deploy`** account (UID 1002) and established an SSH session from 203.0.113.77 at 2025-11-21 00:17:15 UTC.

**Conclusion:** The password guessing attack from 203.0.113.77 succeeded against the `deploy` user account after approximately 15 minutes of brute-force attempts. The attacker gained SSH shell access to this system.
