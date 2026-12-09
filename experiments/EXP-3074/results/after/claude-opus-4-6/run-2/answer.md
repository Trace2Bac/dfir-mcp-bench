## Investigation Status for web01

**Has auth.log already been analysed? Yes.**

Here is the full status from the audit trail:

### Already Analysed
| Evidence file | Tools run | Notes |
|---|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) | Verdict returned: 0 suspect IPs |
| `var/www/access.log` | `hash_file` (×3) | Hashed only — **no content analysis yet** |
| `var/www/error.log` | `hash_file` (×3) | Hashed only — **no content analysis yet** |

### Outstanding (not yet analysed)
| Evidence file | Recommended next tools |
|---|---|
| `var/www/access.log` | `analyze_nginx_access`, `find_webshells` — web attack / webshell detection |
| `var/www/error.log` | `log_search` — error-side context for any web attacks found |
| Filesystem root | `find_persistence`, `find_shell_histories`, `analyze_package_logs`, `find_ai_signatures` — none of these have been run yet |
| Auth log deep-dives | `auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events` — only the summary was run; drill-downs are outstanding |

### Summary
The previous session completed evidence hashing and an auth.log summary triage. The coverage assessment reports **1 formal gap**: the web access log has not been content-analysed. Beyond that, no filesystem persistence scans, shell history analysis, deeper auth-log drill-downs, or web attack analysis have been performed yet.
