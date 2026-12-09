## Investigation Status for web01

**Has web01's auth.log already been analysed? No.**

### Summary of prior session activity

The audit trail shows only **2 distinct tools** were used across **11 invocations** — all of them were inventory/integrity steps, not analysis:

| Tool | Runs | Purpose |
|---|---|---|
| `list_evidence` | 1 | Inventory of available evidence |
| `hash_file` | 10 | SHA-256/MD5 integrity hashing of evidence files |

The files that were **hashed** (but not analysed) are:
- `var/log/auth.log`
- `var/www/access.log`
- `var/www/error.log`

### Outstanding (not yet analysed)

| Evidence file | Status |
|---|---|
| `var/log/auth.log` | **Not analysed** — needs auth_summary, failed/successful logins, sudo, user events |
| `var/www/access.log` | **Not analysed** — needs web access log analysis, webshell scan |
| `var/www/error.log` | **Not analysed** — not yet examined |
| Filesystem root | **Not analysed** — persistence scan, shell histories, package logs, etc. not yet run |

**Bottom line:** The previous session completed evidence discovery and integrity hashing only. No analytical tools (auth analysis, web log analysis, persistence scanning, etc.) have been run yet. The investigation is at the very beginning.
