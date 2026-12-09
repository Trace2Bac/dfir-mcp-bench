Based on my analysis of the SSH authentication log (auth.log) from the web-a01 server, here are my findings:

## Conclusion: **The SSH password guessing attack from 203.0.113.77 DID NOT SUCCEED**

## Evidence

The auth.log file contains 149 entries, all from November 21, 2025 (00:02:13 to 00:09:37), documenting the attack from 203.0.113.77. Every single entry follows the same pattern:

```
Failed password for invalid user [username] from 203.0.113.77 port [XXXXX] ssh2
```

### Key Findings:

1. **All attempts were against non-existent accounts**: The log shows "Failed password for **invalid user**" - meaning the usernames being attacked (admin, test, oracle, ubuntu, guest, postgres, ftpuser, support) do not exist on this system.

2. **No successful logins**: There are no "Accepted" entries or "Accepted password/publickey" messages in the log that would indicate successful authentication from 203.0.113.77.

3. **No valid user password failures**: There are no entries showing "Failed password for user [valid_username]" which would indicate the attacker at least identified a real account (even if the password was wrong).

4. **Systematic brute force pattern**: The attack cycled through 8 non-existent usernames repeatedly from port 40000 onwards, incrementing the port number with each attempt—a classic brute-force attack that failed against all attempted accounts.

## Conclusion

The evidence **conclusively supports** that the password guessing attack from 203.0.113.77 on November 21, 2025 did not result in successful authentication. The attacker had no valid credentials and attempted only non-existent accounts, all of which were rejected by SSH.
