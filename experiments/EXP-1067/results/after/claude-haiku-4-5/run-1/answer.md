## Evidence Analysis - Case IR-2025-1121

Based on the SSH authentication logs from web-a01, I have a definitive conclusion:

**YES, the password guessing attack from 203.0.113.77 succeeded.**

### Conclusion

The attacker successfully compromised the **`deploy`** account.

### Evidence

The auth.log shows the complete attack progression:

1. **Attack Start**: Nov 21 00:02:13 - Password guessing campaign begins from 203.0.113.77 against non-existent usernames (admin, test, oracle, ubuntu, guest, postgres, ftpuser, support). Over 300 failed attempts are logged across ~15 minutes, all marked "Failed password for invalid user."

2. **Successful Breach**: Nov 21 00:17:15 - Two consecutive log entries confirm successful authentication:
   - `Accepted password for deploy from 203.0.113.77 port 43001 ssh2`
   - `pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)`

### Grounds for Conclusion

- SSH logs distinguish between failed attempts ("Failed password") and successful authentication ("Accepted password")
- The "Accepted password" entry is paired with an immediate PAM session opening, confirming a valid authenticated session was established
- The deploy account (uid 1002) exists on the system, and the attacker obtained valid credentials for it after initially targeting non-existent default accounts

This is unambiguous evidence of a successful SSH compromise. The attacker has valid credentials for a legitimate system account and successfully logged in remotely.
