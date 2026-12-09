## Investigation Status for host web01

### Has web01's auth.log already been analysed?

**Yes.** `auth_summary` was run against `${EVIDENCE}/var/log/auth.log` (verdict: 0 suspect IPs). Evidence hashes were also captured for it.

### Already analysed

| Evidence file | Tools run | Notes |
|---|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) | Summary complete; no suspect IPs flagged |

### Outstanding (not yet analysed)

| Evidence file | Recommended tools | Notes |
|---|---|---|
| `var/www/access.log` | `analyze_nginx_access`, `find_webshells` | Hashed but never content-analysed (the audit trail has a parse corruption near this entry, but the coverage checker confirms no readable analysis record) |
| `var/www/error.log` | `log_search` | Hashed only; no content analysis recorded |
| Filesystem root | `find_persistence`, `find_shell_histories`, `find_webshells`, `find_ai_signatures`, etc. | No filesystem-wide scans recorded |

### Additional notes
- 12 total tool calls were recorded in the prior session: 1 `list_evidence`, 1 `auth_summary`, and 10 `hash_file` calls (repeated hashing of the same three log files).
- Deeper auth-log drilldowns (`auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events`) have **not** been run yet.
- No timeline, persistence scan, webshell scan, or IOC extraction has been performed.
- The coverage checker reports **1 formal gap**: the web access log has not been examined.
