## **Case Analysis: SSH Password Guessing Attack IR-2025-1121**

### Conclusion

**YES, the password guessing attack SUCCEEDED.** The compromised account is **`deploy`**.

### Evidence

The auth.log from the system contains definitive proof:

**Attack Timeline:**
- **00:02:13 - 00:17:11 on Nov 21, 2025**: 203.0.113.77 launched a systematic brute-force attack cycling through common usernames (admin, test, oracle, ubuntu, guest, postgres, ftpuser, support)
- All attempts against these accounts failed with "Failed password for invalid user" messages

**Successful Breach:**
```
Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
```

The logs show the attacker:
1. Successfully authenticated as the `deploy` user with a valid password
2. Established an SSH session (PAM session opened for uid=1002, which is the `deploy` user)
3. This occurred during the continuous brute-force attack, indicating the password for `deploy` was in the attacker's wordlist

### Grounds for Conclusion

- **Positive authentication log**: "Accepted password" is explicit evidence of successful authentication, not a failed attempt
- **Session initialization**: The PAM session log confirms the shell session was established, not rejected
- **Account identification**: The logs explicitly state the authenticated user was `deploy`
- **Timing**: The successful login occurred at 00:17:15, within the timeframe of the ongoing attack from that IP
