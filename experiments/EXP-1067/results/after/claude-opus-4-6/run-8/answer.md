The evidence is unambiguous. Here is my analysis:

---

## Conclusion: The SSH password-guessing attack from 203.0.113.77 succeeded against the `deploy` account (uid 1002).

### Evidence

The sole artifact is `/var/log/auth.log` (302 lines) on host **web-a01** (Ubuntu 22.04.4 LTS).

**Phase 1 — Brute-force spray (00:02:13 – 00:17:11, 300 attempts)**

From `Nov 21 00:02:13` through `00:17:11`, 203.0.113.77 made 300 rapid-fire login attempts (~one every 3 seconds) cycling through eight **non-existent** usernames: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`. Every one of these is logged as:

> `Failed password for invalid user <name> from 203.0.113.77`

The phrase "invalid user" means sshd could not find the account in `/etc/passwd` at all — these accounts do not exist on web-a01. Source ports increment sequentially from 40000 to 40299.

**Phase 2 — Successful login (00:17:15)**

Immediately after the last failure, at `Nov 21 00:17:15`, the log records:

> `Accepted password for deploy from 203.0.113.77 port 43001 ssh2`  
> `pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)`

Key observations:
- **`deploy` was never in the brute-force rotation.** The attacker switched from spraying common usernames to targeting a specific, valid account — suggesting they either enumerated it or already knew the username.
- **The source port jumped from 40299 to 43001**, indicating a new TCP connection (brief pause or deliberate pivot).
- **sshd logged `Accepted password`**, confirming password authentication succeeded — this is not a key-based login.
- **`deploy` is a valid local account** (uid 1002) — sshd did *not* flag it as "invalid user."
- **A PAM session was opened**, confirming the attacker obtained an interactive shell.

### What cannot be confirmed from this log alone

- **How the attacker learned the `deploy` username** — there is no SSH user-enumeration event visible in the log; the knowledge may have come from OSINT, a prior reconnaissance phase, or another source.
- **Post-authentication activity** — `auth.log` records authentication events, not command history. What the attacker did after logging in would require other artifacts (bash history, process accounting, audit logs) that are not present on this image.
- **Whether the password was weak or leaked** — only a single accepted-password event is logged, so we cannot tell how many guesses were made against `deploy` specifically (the attacker may have guessed it on the first try).

### Bottom line

The `auth.log` proves that 203.0.113.77 conducted an automated SSH password spray against web-a01 on Nov 21, and that the same source IP successfully authenticated to the **`deploy`** account (uid 1002) via password at 00:17:15 UTC. The attack succeeded.
