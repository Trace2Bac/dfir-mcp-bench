Based on the complete auth.log analysis, I have a clear answer. The evidence shows that all 149 login attempts from 203.0.113.77 on November 21, 2025, failed and were directed at non-existent user accounts.

## Finding

**The SSH password guessing attack from 203.0.113.77 did NOT succeed.**

## Evidence and Analysis

**What the logs show:**

All 149 entries in `/var/log/auth.log` for the attack on 2025-11-21 follow this pattern:
- `Failed password for invalid user [username] from 203.0.113.77 port [port] ssh2`

The critical phrase is **"invalid user"** — this means the attacker was guessing usernames that don't exist on the system. The attempted accounts were:
- admin
- test  
- oracle
- ubuntu
- guest
- postgres
- ftpuser
- support

**Attack timeline:** 00:02:13 to 00:09:37 (November 21, 2025)

**Why the attack failed:**

1. **Non-existent usernames**: All attempts were against invalid/non-existent user accounts. SSH rejects these attempts before even checking the password.

2. **No successful logins**: There are no "Accepted password" or "Accepted publickey" entries from 203.0.113.77 anywhere in the auth log.

3. **Standard brute-force behavior**: This is typical of mass-scanning attacks that cycle through common default usernames without prior knowledge of what accounts exist on the target system.

## Conclusion

**The evidence confirms with high confidence that the attack failed — no account was compromised.**
