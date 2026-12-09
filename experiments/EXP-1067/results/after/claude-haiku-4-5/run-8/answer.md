## Conclusion

**Yes, the password guessing attack succeeded.** The compromised account is **deploy**.

## Evidence

The auth.log file shows a clear pattern:

1. **Failed attempts (Nov 21 00:02:13 - 00:17:11)**: The attacker at 203.0.113.77 systematically attempted passwords against invalid/non-existent users (admin, test, oracle, ubuntu, guest, postgres, ftpuser, support), cycling through these names repeatedly across ~300 failed login attempts.

2. **Successful compromise (Nov 21 00:17:15)**: After this brute-force sequence, the logs show:
   ```
   Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
   Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
   ```

This represents a successful SSH authentication followed by an authenticated session for the **deploy** user account. The attacker had transitioned from attacking invalid users to successfully compromising a real, valid account on the system.
