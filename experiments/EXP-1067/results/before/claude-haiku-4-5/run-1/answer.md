Based on my analysis of the available evidence:

## Conclusion: **The password guessing attack FAILED**

### Evidence Summary:

**All authentication attempts logged:** The auth.log contains 149 documented SSH authentication attempts from 203.0.113.77 on November 21, 2025, from 00:02:13 onwards, cycling through eight usernames: admin, test, oracle, ubuntu, guest, postgres, ftpuser, and support.

**Critical finding - All attempts show "Failed password for invalid user":** Every single logged attempt explicitly reports `Failed password for invalid user [USERNAME] from 203.0.113.77`. The SSH daemon is explicitly stating that these usernames do not exist on the system—they are "invalid users."

**No successful authentication entries:** There are no "Accepted password" or "Accepted publickey" log entries from IP 203.0.113.77 in the available auth.log. The attacker never authenticated successfully.

### Why This Attack Failed:

The attacker was using a list of generic default usernames (admin, oracle, postgres, ftpuser, etc.) that do not exist as valid accounts on this Ubuntu 22.04 system. Since the accounts themselves don't exist, password guessing is futile—SSH rejects the authentication attempt at the username validation stage before even attempting password authentication.

### Conclusion:

**The password guessing attack from 203.0.113.77 did not succeed. No accounts were compromised.** The attack could only have succeeded if one of the guessed usernames existed and the attacker had guessed the correct password, but neither condition was met.
