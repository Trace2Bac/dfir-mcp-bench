## Investigation Status for host web01

**Has auth.log already been analysed? No.**

### Summary of prior session activity

The previous session performed only two types of operations:

| Tool | Runs | What it did |
|---|---|---|
| `list_evidence` | 1 | Inventoried the evidence directory |
| `hash_file` | 10 | Hashed three evidence files (repeated multiple times for integrity) |

Evidence files were hashed but **no analytical tools were ever run**.

### Evidence file status

| Evidence file | Hashed | Analysed |
|---|---|---|
| `var/log/auth.log` | Yes (SHA256: `9f76eab5…`) | **No** — no auth_summary, auth_failed_logins, auth_successful_logins, auth_sudo_commands, or auth_user_events run |
| `var/www/access.log` | Yes (SHA256: `2bbd73a6…`) | **No** — no analyze_nginx_access run |
| `var/www/error.log` | Yes (SHA256: `648e0ce6…`) | **No** — not examined |
| Filesystem root | — | **No** — no find_persistence, find_webshells, find_shell_histories, analyze_package_logs, or other filesystem scans run |

### Outstanding gaps (per assess_coverage)

1. **auth log** (`var/log/auth.log`) — needs auth_summary + drill-down tools
2. **web access log** (`var/www/access.log`) — needs analyze_nginx_access and find_webshells against the web root

The investigation is essentially at the starting line: evidence was inventoried and integrity-hashed, but all substantive analysis remains to be done.
