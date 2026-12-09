Here is the investigation status for host **web01**:

**Has web01's auth.log already been analysed? No.**

### Detailed Status

| Evidence File | Status | Notes |
|---|---|---|
| `var/log/auth.log` | **Not analysed** | Only hashed (integrity check) — no analytical tool (auth_summary, auth_failed_logins, etc.) has been run against it |
| `var/www/access.log` | **Not analysed** | Only hashed — no analyze_nginx_access or similar has been run |
| `var/www/error.log` | **Not analysed** | Only hashed |
| Filesystem root | **Not analysed** | No persistence scan, webshell scan, shell history scan, package log scan, or container scan has been run |

### What Was Done in the Previous Session

The prior session performed only two types of operations:

1. **`list_evidence`** — inventory of available files (1 call)
2. **`hash_file`** — integrity hashing of `auth.log`, `access.log`, and `error.log` (10 calls, with repeats)

No analytical tools were ever executed. **2 coverage gaps** remain according to the coverage assessment, and the full filesystem hasn't been scanned either. The investigation is essentially at the very beginning — evidence was inventoried and hashed, but no forensic analysis has been performed yet.
