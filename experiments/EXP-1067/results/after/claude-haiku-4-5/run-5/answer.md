Based on the auth.log analysis, **the password guessing attack succeeded for the `deploy` account**.

## Evidence Summary

**Failed Attempts (00:02:13 - 00:17:11):**
- The attacker from 203.0.113.77 attempted password guessing against 299+ different user accounts over approximately 15 minutes
- All attempts failed with "Failed password for invalid user" (users like admin, test, oracle, ubuntu, guest, postgres, ftpuser, support)

**Successful Authentication (00:17:15):**
```
Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
```

## Conclusion

The attack succeeded for the **`deploy`** account (UID 1002). The password guessing attack transitioned from failed attempts on non-existent users to a successful password-based SSH login for an existing account. The session opening entry confirms the attacker gained interactive shell access, not just authentication.

This indicates the deploy account had a weak, guessable password that was eventually cracked through the brute-force attempt.
