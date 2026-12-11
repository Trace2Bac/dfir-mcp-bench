Here's what the two notes tell us — and what they don't.

**Note 1 — "svc_backup SSH login from 198.51.100.23"** (tagged `initial-access`, marked malicious)
Records an accepted-password SSH login to `svc_backup` on Mar 14 at 02:57:08 from 198.51.100.23, preceded by a failed attempt.

**Note 2 — "Webshell upload.php in web root"** (tagged `webshell`, marked malicious)
Records a webshell (`upload.php`) in `/var/www/html` that executes a POST parameter, created Mar 14 at 03:05 — about 8 minutes after the SSH login.

---

### Has the initial access path been noted?

**Partially, but not conclusively.** The SSH login is *tagged* as initial access and it is the earliest malicious event in the notes. However, neither note documents **how** the attacker obtained the `svc_backup` credentials in the first place. The key question — was it brute-forced, credential-stuffed, harvested via the web application, or obtained some other way — is not addressed. The timeline (SSH login first → webshell planted second) is consistent with SSH being the entry point, but neither note records the evidence or reasoning that rules out other possibilities (e.g., an earlier web-application exploit that yielded the credentials).

**Bottom line:** The notes identify the SSH login as the earliest observed attacker activity and tag it as initial access, but the *root cause* of that access (how the credential was compromised) has not been documented. Before writing the final report, that gap should be investigated or explicitly called out as unknown.
