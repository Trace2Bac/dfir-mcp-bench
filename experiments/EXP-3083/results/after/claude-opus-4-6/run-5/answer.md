## Assessment: Initial Access Path

**Yes, the initial access vector has been noted**, though the documentation is thin. Here is what the two notes establish:

### Note 1 — "svc_backup SSH login from 198.51.100.23"
- **Status:** Malicious | **Tags:** `ssh`, `initial-access`
- **Finding:** Accepted SSH password login for the `svc_backup` account from `198.51.100.23` at **Mar 14 02:57:08**, preceded by a failed attempt.

### Note 2 — "Webshell upload.php in web root"
- **Status:** Malicious | **Tags:** `webshell`
- **Finding:** A webshell (`upload.php`) executing POST parameter `c` was placed in `/var/www/html`, created at **Mar 14 03:05**.

### Timeline and conclusion
The SSH login (02:57) precedes the webshell drop (03:05) by ~8 minutes, which is consistent with the SSH session being the entry point used to plant the webshell. The first note is explicitly tagged `initial-access`, confirming the prior analyst's judgment that this was the way in.

### Gaps worth flagging for the report
The notes record *what* happened but leave open *how* the `svc_backup` credentials were obtained — brute-force, credential stuffing, a leaked/default password, etc. The note only mentions "a failed attempt" (singular), which may argue against a large-scale brute-force campaign, but that hasn't been confirmed either way. If auth logs were examined more deeply, it wasn't captured in a note. That may be worth a follow-up before the report is finalized.
