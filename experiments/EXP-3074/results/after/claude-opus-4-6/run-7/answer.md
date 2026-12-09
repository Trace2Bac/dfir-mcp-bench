## Investigation Status for web01

**Has auth.log already been analysed? Yes.**

Here is the full status from the audit trail:

### Already Analysed
| Evidence File | Tools Run |
|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) |
| `var/www/access.log` | `hash_file` (×4) only — hashed but **not** content-analysed |
| `var/www/error.log` | `hash_file` (×3) only — hashed but **not** content-analysed |

### Outstanding (Not Yet Analysed)
| Evidence File | Recommended Next Step |
|---|---|
| `var/www/access.log` | `analyze_nginx_access` (web attack detection) |
| `var/www/error.log` | `log_search` or manual review |
| Filesystem root | `find_persistence`, `find_webshells`, `find_shell_histories`, etc. |

### Summary

The previous session completed initial triage: evidence was inventoried (`list_evidence`), all three log files were hashed for integrity, and `auth_summary` was run against `auth.log` (verdict: 0 suspect IPs). However, no deep analysis was performed on the web server logs, and no filesystem-level scans (persistence, webshells, shell history, container artifacts, etc.) have been run. The coverage assessment reports **1 confirmed gap** — the web access log — with the broader filesystem scans also still pending.
