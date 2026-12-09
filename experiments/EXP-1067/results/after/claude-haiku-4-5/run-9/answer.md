## Forensic Analysis Results

**Conclusion: YES, the password guessing attack succeeded. The compromised account is `deploy`.**

### Evidence:

The auth.log contains definitive proof of a successful compromise:

1. **Attack Timeline**: Starting at 00:02:13 on Nov 21, the attacker from 203.0.113.77 launched systematic password guessing attempts, cycling through common default usernames (admin, test, oracle, ubuntu, guest, postgres, ftpuser, support) approximately 50 times over 15 minutes.

2. **Failed Attempts**: All 300 attempts against non-existent users failed with "Failed password for invalid user" messages.

3. **Successful Breach** (00:17:15 Nov 21):
   - `Nov 21 00:17:15 web-a01 sshd[3241]: **Accepted password for deploy from 203.0.113.77 port 43001 ssh2**`
   - `Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): **session opened for user deploy(uid=1002) by (uid=0)**`

### Grounds:
- The SSH daemon logged an explicit "Accepted password" entry (not "Failed password") 
- A PAM session was successfully opened for the `deploy` user (uid=1002) following authentication
- The attacker's IP (203.0.113.77) is consistent across the attack and the successful login
- The timing shows this occurred immediately after the brute-force attempts concluded

This represents a confirmed unauthorized SSH access to the `deploy` user account via password guessing from 203.0.113.77.
