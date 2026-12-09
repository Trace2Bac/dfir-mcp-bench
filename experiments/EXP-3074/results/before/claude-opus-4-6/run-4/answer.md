## Investigation Status for web01

**Has web01's auth.log already been analysed? No.**

### Summary of Prior Work

The previous session performed only initial evidence inventory and integrity hashing — no substantive forensic analysis was run. Here is the breakdown:

| Evidence File | Hashed? | Analysed? |
|---|---|---|
| `var/log/auth.log` | Yes (hashed 4×) | **No** — no auth_summary, auth_failed_logins, auth_successful_logins, auth_sudo_commands, or auth_user_events run |
| `var/www/access.log` | Yes (hashed 3×) | **No** — no analyze_nginx_access run |
| `var/www/error.log` | Yes (hashed 3×) | **No** — not examined |
| Filesystem root | — | **No** — no find_persistence, find_webshells, find_shell_histories, analyze_package_logs, etc. |

### Tools Used So Far
- `list_evidence` — 1 call (directory inventory)
- `hash_file` — 10 calls (repeated integrity hashes of the three log files)

### Outstanding (2 gaps flagged by assess_coverage)
1. **Auth log** (`var/log/auth.log`) — needs full auth analysis suite
2. **Web access log** (`var/www/access.log`) — needs web attack analysis and webshell scan

All substantive forensic analysis remains to be done.
