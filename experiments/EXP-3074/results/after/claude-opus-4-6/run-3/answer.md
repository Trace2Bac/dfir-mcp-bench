## Investigation Status for web01

**Has auth.log already been analysed? Yes.**

Here is the full status from the audit trail:

### Already Analysed
| Evidence file | Tools run |
|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) |
| `var/www/access.log` | `hash_file` (×4) only — **no content analysis** |
| `var/www/error.log` | `hash_file` (×4) only — **no content analysis** |

The `auth_summary` tool was run against `var/log/auth.log` and returned a verdict of "0 suspect IPs". The log files were hashed for integrity but that's all.

### Outstanding (not yet analysed)
| Evidence file | What's needed |
|---|---|
| `var/www/access.log` | `analyze_nginx_access` (web attack detection) |
| `var/www/error.log` | Content review / log search |
| Filesystem root | `find_persistence`, `find_webshells`, `find_shell_histories`, `analyze_package_logs`, etc. |
| Auth log deep-dives | `auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events` |

**Summary:** Only 3 distinct tools have been used across 12 calls. The previous session hashed files and ran an initial auth summary, but the substantive analysis (web log inspection, persistence scanning, shell history review, webshell hunting, etc.) is all still outstanding. The coverage assessment reports **1 formally tracked gap** (web access log) but in practice nearly all investigative depth remains to be done.
