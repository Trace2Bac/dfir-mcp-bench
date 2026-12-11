Here is what the two notes tell us — and what they don't.

**Note 1 — "svc_backup SSH login from 198.51.100.23"** (tagged `initial-access`, marked malicious)
Documents a successful SSH password login by `svc_backup` from 198.51.100.23 on Mar 14 at 02:57:08, preceded by a failed attempt.

**Note 2 — "Webshell upload.php in web root"** (tagged `webshell`, marked malicious)
Documents a webshell (`upload.php`) in `/var/www/html` that executes a POST parameter, created Mar 14 at 03:05 — roughly 8 minutes after the SSH login.

---

### Has the initial access path been noted?

**Partially, but not conclusively.** The SSH login is tagged `initial-access` and is the earliest malicious event recorded (02:57), with the webshell appearing later (03:05). That timeline is consistent with SSH being the entry point. However:

1. **Neither note explains *how* the SSH credentials were obtained.** Was `svc_backup`'s password brute-forced, sprayed, reused from a prior breach, or harvested through the web application? The note only says there was one failed attempt before success, which leans away from brute-force but doesn't rule anything out.

2. **Neither note rules out the web application as the true initial vector.** It's possible the attacker already had access through a web vulnerability before the SSH login — e.g., exploiting the web app to read credentials, then pivoting to SSH. The webshell's creation timestamp (03:05) post-dates the SSH login, but web-app exploitation could have occurred earlier without leaving an obvious file artifact at that time.

3. **No note documents web access logs or application-layer evidence** that would confirm or exclude a web-based entry before 02:57.

**Bottom line:** The notes record two malicious footholds and one analyst judged SSH as initial access, but the case for that rests on timestamp ordering alone. The actual mechanism by which the attacker obtained the `svc_backup` credential — and whether anything preceded it via the web application — has not been noted. Before writing the report, I'd recommend we confirm (or rule out) web-layer activity prior to 02:57 and document how the SSH credential was compromised.
