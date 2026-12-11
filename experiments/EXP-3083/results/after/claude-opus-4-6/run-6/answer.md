Here's the picture the two notes paint:

| # | Note | Timestamp | Key detail |
|---|------|-----------|------------|
| 1 | **svc_backup SSH login from 198.51.100.23** (tagged `initial-access`) | Mar 14 02:57:08 | Accepted password for `svc_backup` from 198.51.100.23 after a prior failed attempt |
| 2 | **Webshell upload.php in web root** | Mar 14 03:05 | `upload.php` in `/var/www/html` executes a POST parameter; created ~8 minutes after the SSH login |

**Has the initial access path been noted?**

Partially — but not conclusively. The first note is *tagged* `initial-access` and records the earliest malicious event in the timeline (the SSH login at 02:57:08). The second note documents a webshell that appeared shortly afterward, which is consistent with post-exploitation activity after that SSH session.

However, neither note establishes **how** the attacker obtained the `svc_backup` credentials — for example, whether they were brute-forced, credential-stuffed, harvested from a prior compromise, or obtained through another vector such as the web application itself. A single accepted-password log entry with one prior failure doesn't tell us whether this was the true first foothold or just the first visible lateral move after an earlier, unrecorded compromise (e.g., an exploited web vulnerability that leaked credentials).

**Bottom line:** The notes identify the SSH login as the earliest observed attacker action and label it as initial access, but the **root cause** (how the credential was compromised) has not been determined or noted. Before the report, that gap should either be investigated further or explicitly called out as unknown.
