Here is the current status of the web01 investigation:

**Has web01's auth.log already been analysed? No.**

### Evidence file status

| Evidence file | Status | Notes |
|---|---|---|
| `var/log/auth.log` | **Not analysed** | Only hashed (SHA-256 integrity check), no analytic tools run against it |
| `var/www/access.log` | **Not analysed** | Only hashed, no analytic tools run against it |
| `var/www/error.log` | **Not analysed** | Only hashed, no analytic tools run against it |

### What was done in the prior session

The audit trail shows only **2 distinct tool types** were used across 11 calls:

- `list_evidence` (1 call) — inventory of available evidence
- `hash_file` (10 calls) — SHA-256/MD5 integrity hashes computed for `auth.log`, `access.log`, and `error.log` (each hashed multiple times)

No analytic tools (e.g., `auth_summary`, `auth_failed_logins`, `analyze_nginx_access`, `find_persistence`, etc.) were ever executed. The prior session essentially completed the evidence-identification step but did not begin substantive analysis.

### Outstanding work (2 gaps flagged by coverage assessment)

1. **Auth log analysis** — `auth_summary`, `auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events` have not been run on `var/log/auth.log`.
2. **Web access log analysis** — `analyze_nginx_access` has not been run on `var/www/access.log`, and `find_webshells` has not been run against the web root.

Additionally, filesystem-level scans (`find_persistence`, `find_shell_histories`, `find_ai_signatures`, `analyze_package_logs`, etc.) have not been performed, nor has a unified timeline been built.
