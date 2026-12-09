## Investigation Status for web01

**Has auth.log already been analysed? Yes.**

Here is the full status from the audit trail:

### Already Analysed
| Evidence File | Tools Run |
|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) |
| `var/www/access.log` | `hash_file` (×4) only — content not analysed* |
| `var/www/error.log` | `hash_file` (×4) only — content not analysed |

\* There is a corrupted entry in the audit log (line 12) that may contain additional analysis of `access.log`, but it cannot be confirmed from the parseable record.

### Outstanding (not yet analysed)
| Evidence File | Recommended Next Steps |
|---|---|
| `var/www/access.log` | `analyze_nginx_access`, then `find_webshells` against the web root |
| `var/www/error.log` | Content analysis (e.g. `log_search`) |
| Filesystem root | `find_persistence`, `find_shell_histories`, `analyze_package_logs`, `find_ai_signatures`, etc. |

### Summary
- **12 tool calls** recorded across **3 distinct tools** (`list_evidence`, `hash_file`, `auth_summary`).
- The `auth_summary` for `auth.log` completed with a verdict of "0 suspect IPs".
- The web access log, error log, and broader filesystem have only been hashed — no substantive forensic analysis has been run on them yet.
- **Coverage verdict: 1+ gaps remain.**
