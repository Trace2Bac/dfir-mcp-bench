## Investigation Status for web01

**Has auth.log already been analysed? Yes.**

Here is the full status from the server's audit trail:

### Already Analysed

| Artifact | Tools Run | Notes |
|---|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) | Summary verdict: 0 suspect IPs |
| `var/www/access.log` | `hash_file` (×4) | Hashed only — **no content analysis** run yet |
| `var/www/error.log` | `hash_file` (×4) | Hashed only — **no content analysis** run yet |

### Outstanding (not yet analysed)

| Artifact | Recommended Next Step |
|---|---|
| `var/www/access.log` | `analyze_nginx_access` — web attack detection, webshell upload chains |
| `var/www/error.log` | `log_search` — correlate with access log findings |
| Filesystem root | `find_persistence`, `find_webshells`, `find_shell_histories`, `find_ai_signatures` |
| Auth log deep-dives | `auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events` (only the summary has been run so far) |
| Package/container artifacts | `analyze_package_logs`, `analyze_container_artifacts`, `verify_package_integrity` |
| Timeline | `build_timeline` — unified cross-artifact timeline |

### Summary

- **3 distinct tools** used across **12 invocations** in the prior session.
- The prior session primarily hashed evidence files and ran an auth summary (which found 0 suspect IPs).
- **1 formal coverage gap** flagged by the server: the web access log has not been content-analysed.
- Substantial filesystem and deep auth-log analysis remains to be done.
