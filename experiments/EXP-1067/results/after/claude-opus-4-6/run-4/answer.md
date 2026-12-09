The disk image contains only `/etc/hostname`, `/etc/os-release`, and `/var/log/auth.log`. That's the full extent of preserved evidence. Here is my analysis.

---

## Conclusion: The password-guessing attack from 203.0.113.77 **succeeded** against the **`deploy`** account.

### Evidence

The `auth.log` file contains 302 lines documenting the full attack sequence on **Nov 21**:

**Phase 1 — Brute-force spray (00:02:13 – 00:17:11)**
- 300 consecutive `Failed password for invalid user` entries from `203.0.113.77`
- The attacker cycled through 8 non-existent usernames in a fixed rotation: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`
- Attempts were automated at a steady rate (~3 seconds apart), incrementing source ports sequentially from 40000 to 40299

**Phase 2 — Successful authentication (00:17:15)**
- Immediately after the failed spray ended, two log entries record a successful compromise:
  ```
  Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
  Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
  ```

### Key observations

1. **The source IP is the same** (`203.0.113.77`) for both the brute-force spray and the successful login, linking the two phases to one actor.
2. **The `deploy` account is a valid local account** (uid 1002) — unlike the 8 usernames tried in the spray, which were all flagged `invalid user` by sshd.
3. **The timing is continuous** — only 4 seconds separate the last failed attempt (00:17:11) from the successful login (00:17:15), indicating a single continuous attack session.
4. **The attacker shifted strategy**: the port jumped from the 40xxx range to 43001 and the PID changed from 2299 to 3241, consistent with the attacker starting a new connection after discovering a valid username.

### Limitations

- The disk image contains only `auth.log`; no `/etc/passwd`, `/etc/shadow`, bash history, `wtmp`/`lastlog`, or syslog are preserved. Therefore:
  - **Post-compromise activity cannot be assessed** from this evidence alone.
  - **How the attacker discovered the `deploy` username** is not shown in this log (the spray only tried generic names, not `deploy`).
  - **Whether the `deploy` password was weak** cannot be confirmed without the shadow file.
