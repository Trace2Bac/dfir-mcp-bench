## Conclusion

**Yes, the password guessing from 203.0.113.77 succeeded — for the `deploy` account (uid 1002).**

### Evidence

The `auth.log` from host `web-a01` (Ubuntu 22.04.4 LTS) contains the full attack and its outcome:

**Phase 1 — Brute-force spray (00:02:13 – 00:17:11)**
- ~300 consecutive `Failed password for invalid user` entries, all from `203.0.113.77`.
- The attacker cycled through 8 non-existent usernames on a loop: `admin`, `test`, `oracle`, `ubuntu`, `guest`, `postgres`, `ftpuser`, `support`.
- Source ports incremented sequentially from 40000 to 40299, one attempt every ~3 seconds — consistent with an automated tool.

**Phase 2 — Successful login (00:17:15)**
- Immediately after the spray stopped, two critical lines appear:
  ```
  Nov 21 00:17:15 web-a01 sshd[3241]: Accepted password for deploy from 203.0.113.77 port 43001 ssh2
  Nov 21 00:17:15 web-a01 sshd[3241]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by (uid=0)
  ```
- Same source IP (`203.0.113.77`), different source port (43001) and sshd PID (3241), indicating either a parallel connection or a fresh one after the spray.
- sshd logged `Accepted password` — this is an authenticated session, not merely an attempt.
- `pam_unix` confirmed the session was actually opened.

### Key observations

- None of the 8 sprayed usernames existed on the system (all logged as "invalid user"). The `deploy` account does exist and was not part of the spray list, suggesting the attacker either already knew about it or discovered it through a separate channel (e.g., enumeration) and then targeted it directly.
- There are no `Failed password for deploy` entries preceding the successful one in this log, so either the attacker got the password right on the first try for that account, or earlier attempts were in a rotated log file not present in this image.
- The log ends at the session-open line — there is no further evidence in `auth.log` of what happened during the session (no additional log files are present in the image to tell us more about post-compromise activity).
