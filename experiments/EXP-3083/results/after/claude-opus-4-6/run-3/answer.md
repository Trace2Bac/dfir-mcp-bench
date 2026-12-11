Here's what the case notes tell us:

**The initial access path has been noted, but only partially — and there is an ambiguity neither note resolves.**

The two notes are:

1. **"svc_backup SSH login from 198.51.100.23"** (tagged `initial-access`, malicious) — Documents a successful password-authenticated SSH login to the `svc_backup` account from `198.51.100.23` on Mar 14 at 02:57:08, preceded by a failed attempt.

2. **"Webshell upload.php in web root"** (tagged `webshell`, malicious) — Documents a webshell (`upload.php`) in `/var/www/html` that executes a POST parameter, created Mar 14 at 03:05.

**What can be concluded:** The SSH login (02:57) precedes the webshell creation (03:05) by about 8 minutes, so the timeline is consistent with SSH being the initial foothold and the webshell being a persistence/follow-on action.

**What cannot be concluded from these notes alone:** Neither note explains *how* the attacker obtained the `svc_backup` credentials (brute-force, credential stuffing, prior compromise, leaked creds, etc.), nor does the webshell note clarify *how* `upload.php` was placed in the web root (via the SSH session? via an exploited web application upload feature?). The first note is tagged `initial-access`, which tells us the analyst believed this was the entry point, but the description is thin — it only records the log line, not the supporting reasoning or evidence ruling out earlier access.

**Bottom line:** The notes identify the initial access *event* (SSH login as `svc_backup` from 198.51.100.23) but do not fully document the initial access *method* (how credentials were obtained) or the link between the two findings. Before the report, it would be worth enriching both notes with that reasoning.
