## Investigation Status for host web01

**Has web01's auth.log already been analysed? No.**

### Summary from the audit trail

The previous session recorded **11 tool calls** using only **2 distinct tools**:

| Tool | Calls | What it did |
|---|---|---|
| `list_evidence` | 1 | Inventoried the evidence directory |
| `hash_file` | 10 | Hashed three log files (repeated multiple times) |

No analytical tools (e.g. `auth_summary`, `auth_failed_logins`, `analyze_nginx_access`, `find_persistence`, etc.) were ever executed.

### Evidence file status

| Evidence file | Hashed? | Analysed? |
|---|---|---|
| `var/log/auth.log` | Yes | **No** — no auth tools run |
| `var/www/access.log` | Yes | **No** — no web-log tools run |
| `var/www/error.log` | Yes | **No** — no tools run |
| Filesystem root (for persistence, webshells, etc.) | — | **No** — no filesystem scans run |

### Verdict

**2 coverage gaps remain.** The previous session only performed evidence intake (listing and hashing). All substantive analysis — auth log triage, web access log analysis, persistence scanning, webshell detection, shell history review, timeline building, and IOC lookups — is still outstanding.
