Based on the auth.log evidence, **yes, the password guessing attack from 203.0.113.77 succeeded — for the `deploy` account.**

**Evidence:**

The log shows two distinct phases:

1. **Brute force phase (00:02:13 to 00:17:11)**: Hundreds of failed password attempts against invalid/non-existent users:
   - admin, test, oracle, ubuntu, guest, postgres, ftpuser, support
   - All logged as "Failed password for **invalid user**"
   - Attempts cycled repeatedly through the same usernames

2. **Successful breach (00:17:15)**:
   ```
   Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
   Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
   ```

The attacker successfully authenticated as the **`deploy`** user (uid=1002). The key distinction is:
- Failed attempts were against "invalid user" accounts (non-existent)
- The successful attempt shows "Accepted password" with a valid user (`deploy`)
- A PAM session immediately opened, confirming the credentials were valid

**Conclusion**: The password guessing attack succeeded with the `deploy` user account on 2025-11-21 at 00:17:15 UTC.
