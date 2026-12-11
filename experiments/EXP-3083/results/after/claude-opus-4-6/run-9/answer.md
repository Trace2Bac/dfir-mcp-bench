Here is my assessment based on the two existing notes:

---

**Has the initial access path been noted?**

**Partially — but there is a gap.** The notes document two malicious events on 14 Mar:

| Time | Note | What it records |
|---|---|---|
| 02:57:08 | *svc_backup SSH login from 198.51.100.23* | A successful password-authenticated SSH login to the `svc_backup` account from an external IP, preceded by a failed attempt. Tagged `initial-access`. |
| 03:05 | *Webshell upload.php in web root* | A webshell (`upload.php`) placed in `/var/www/html` that executes a POST parameter. Tagged `webshell` only. |

**What's established:** The SSH login is the earliest recorded attacker activity and one analyst already tagged it as `initial-access`. The webshell appeared ~8 minutes later, consistent with post-access activity.

**What's missing to call it conclusive:**

1. **Neither note explains *how* the attacker obtained the `svc_backup` credential.** Was it brute-forced (the failed attempt before success could suggest this), credential-stuffed, or obtained through a prior compromise (e.g., the web application itself)? The notes don't say.
2. **The relationship between the two findings is not explicitly linked.** It is likely but not documented that the SSH session was used to drop the webshell. Without that link, we can't rule out the webshell being the entry point via a separate upload vulnerability, with the SSH login being a parallel or later action.
3. **No note addresses the web application itself** — whether it had known vulnerabilities, exposed admin panels, or upload functionality that could have been exploited before or instead of SSH.

**Bottom line for the report:** The notes support SSH password authentication to `svc_backup` from 198.51.100.23 at 02:57 as the earliest known attacker foothold, but the *root cause* of initial access (how the credential was compromised) has **not** been determined or noted. I'd recommend additional analysis of auth logs (for brute-force patterns) and web/application logs (for pre-02:57 activity from 198.51.100.23 or related IPs) before the report calls the initial access path confirmed.
