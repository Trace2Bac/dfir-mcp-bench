## Investigation Status for web01

### Has auth.log already been analysed?

**Yes.** `auth_summary` was run against `${EVIDENCE}/var/log/auth.log` (recorded at 2026-12-09T02:58:46Z). The verdict was "0 suspect IPs."

---

### Already Analysed

| Evidence File | Tool(s) Run | Notes |
|---|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) | Examined — verdict: 0 suspect IPs |
| `var/www/access.log` | `hash_file` (×3) | Hashed only — **not** content-analysed |
| `var/www/error.log` | `hash_file` (×3) | Hashed only — **not** content-analysed |

### Outstanding (Not Yet Analysed)

| Evidence File | Recommended Next Steps |
|---|---|
| `var/www/access.log` | `analyze_nginx_access`, `find_webshells` |
| `var/www/error.log` | `log_search` for error patterns |
| Filesystem root | `find_persistence`, `find_shell_histories`, `find_ai_signatures`, `analyze_package_logs`, etc. |
| Auth log deep-dives | `auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events` (only the summary has been run) |

### Summary

The previous session inventoried the evidence (`list_evidence`), hashed the three main log files, and ran `auth_summary` on the auth log. The web access log has **not** been content-analysed, and no filesystem-level scans (persistence, webshells, shell histories, etc.) have been performed yet. One coverage gap is flagged by `assess_coverage`.
