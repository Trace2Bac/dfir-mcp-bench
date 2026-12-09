## Conclusion

**YES, the password guessing attack from 203.0.113.77 succeeded for the `deploy` account.**

### Evidence

The SSH authentication log (`/var/log/auth.log`) contains definitive proof:

**Attack Timeline:**
- **00:02:13 - 00:17:11:** Approximately 300 failed password attempts from 203.0.113.77 targeting common usernames (admin, test, oracle, ubuntu, guest, postgres, ftpuser, support). All logged as "invalid user" — these accounts do not exist on the system.

- **00:17:15 (Nov 21, 2025):** Successful authentication:
  ```
  Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
  Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
  ```

The logs show the attacker systematically attempted ~43 different nonexistent accounts (cycling through 8 common usernames repeatedly) before successfully guessing the password for the **`deploy`** account. The "Accepted password" entry combined with the PAM session opening confirms not just an authentication success, but an actual SSH session established with valid credentials.

**Compromised Account:** `deploy` (UID 1002)
