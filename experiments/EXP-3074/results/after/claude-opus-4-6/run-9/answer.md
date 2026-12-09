## Investigation Status for web01

**Has auth.log already been analysed? Yes.**

Here is the full status from the recorded audit trail:

### Already Analysed
| Evidence File | Tools Run |
|---|---|
| `var/log/auth.log` | `auth_summary`, `hash_file` (×4) |
| `var/www/access.log` | `hash_file` (×4) only — hashed but **not** content-analysed |
| `var/www/error.log` | `hash_file` (×3) only — hashed but **not** content-analysed |

### Outstanding (Not Yet Analysed)
| Evidence File | Recommended Next Steps |
|---|---|
| `var/www/access.log` | `analyze_nginx_access`, `find_webshells` |
| `var/www/error.log` | Log search / review |
| Filesystem root | `find_persistence`, `find_shell_histories`, `find_ai_signatures`, `analyze_package_logs`, etc. |

### Summary
- **3 distinct tools** have been used across **12 recorded invocations** in the prior session.
- `auth_summary` was run on `auth.log` — it returned a verdict of **0 suspect IPs** — but deeper auth-log drilldowns (failed logins, successful logins, sudo commands, user events) have not yet been run.
- The web access log and error log were hashed for integrity but their content has not been examined yet.
- Filesystem-level scans (persistence, webshells, shell histories, containers, package integrity, etc.) have not been started.

**Verdict: 1 confirmed gap** (web access log content analysis), plus multiple filesystem and deeper auth-log analyses still outstanding.
