## Investigation Status for web01

**Has auth.log already been analysed? No.**

### Summary of prior session activity

The previous session only performed two types of operations:

| Tool | Invocations | What it did |
|---|---|---|
| `list_evidence` | 1 | Inventoried available evidence |
| `hash_file` | 10 | Hashed evidence files for integrity (auth.log, access.log, error.log — repeated multiple times) |

No analytical tools (e.g., `auth_summary`, `auth_failed_logins`, `analyze_nginx_access`, `find_persistence`, etc.) were ever run.

### Evidence files — status

| Evidence file | Hashed | Analysed |
|---|---|---|
| `var/log/auth.log` | Yes | **No** |
| `var/www/access.log` | Yes | **No** |
| `var/www/error.log` | Yes | **No** |

### Outstanding work (2 gaps)

1. **auth.log** — needs `auth_summary`, `auth_failed_logins`, `auth_successful_logins`, `auth_sudo_commands`, `auth_user_events`
2. **web access log** — needs `analyze_nginx_access`, plus `find_webshells` / `find_persistence` against the filesystem root

The investigation is effectively at the starting line — evidence was inventoried and hashed but no analysis has been performed yet.
