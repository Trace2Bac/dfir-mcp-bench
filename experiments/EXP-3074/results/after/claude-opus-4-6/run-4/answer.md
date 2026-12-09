## Investigation Status for host web01

### Has auth.log already been analysed?
**Yes.** `auth_summary` was run against `${EVIDENCE}/var/log/auth.log` (recorded at 2026-12-09T02:58:25Z). The verdict was "0 suspect IPs."

### Evidence files — analysis status

| Evidence file | Analysed? | Details |
|---|---|---|
| `var/log/auth.log` | **Yes** | `auth_summary` completed; files hashed (×4). Only the high-level summary was run — deeper drills (failed logins, successful logins, sudo commands, user events) have **not** been run yet. |
| `var/www/access.log` | **No** | Hashed (×4) but `analyze_nginx_access` has never been run against it. |
| `var/www/error.log` | **No** | Hashed (×3) only; no content analysis performed. |
| Filesystem root (for persistence, webshells, shell histories, etc.) | **No** | `find_persistence`, `find_webshells`, `find_shell_histories`, `analyze_container_artifacts`, `find_ai_signatures`, `find_timestamp_anomalies`, and `verify_package_integrity` have not been run. |

### Outstanding gaps (per `assess_coverage`)

1. **Web server access log** (`var/www/access.log`) — needs `analyze_nginx_access` and `find_webshells`.
2. **Auth log deep-dives** — `auth_summary` ran, but none of the drill-down tools (failed logins, successful logins, sudo commands, user events) have been executed.
3. **Filesystem-level scans** — persistence, webshells, shell histories, package integrity, container artifacts, timestamp anomalies, and AI signatures are all unexamined.
4. **No timeline** has been built, no IOC lookups performed, and no findings have been finalized.

In short: the previous session completed initial evidence discovery, hashed the key log files, and ran a single `auth_summary` on `auth.log`. Everything else remains outstanding.
