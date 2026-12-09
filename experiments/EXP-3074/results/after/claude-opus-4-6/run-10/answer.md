## Investigation Status for web01

**Has auth.log already been analysed? Yes.**

Here is the full status from the audit trail:

### Already Analysed
| Evidence file | Tools run |
|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) |
| `var/www/access.log` | `hash_file` (×4) only — **no content analysis** |
| `var/www/error.log` | `hash_file` (×4) only — **no content analysis** |

### Outstanding (not yet analysed)
| Evidence file | What's needed |
|---|---|
| `var/www/access.log` | Content analysis (`analyze_nginx_access`), webshell scanning |
| `var/www/error.log` | Log search / review |
| Filesystem root | `find_persistence`, `find_webshells`, `find_shell_histories`, `analyze_container_artifacts`, etc. |
| Auth log deep-dives | `auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events` (only `auth_summary` was run) |

### Summary
The previous session completed evidence hashing and ran `auth_summary` on the auth log (verdict: 0 suspect IPs). Everything else — web log analysis, persistence scanning, shell histories, deeper auth-log drill-downs, IOC extraction, and timeline building — remains outstanding.

**Note:** There is a minor corruption in one line of the audit trail (`audit.json` line 12), but the system recovered the entry that followed it. The coverage assessment flags 1 gap in the readable record (the web access log).
