The WAL file can't be opened directly — it's a write-ahead log that SQLite normally replays alongside the main database. Because the forensic extraction likely placed them under different names, uncommitted WAL transactions may not have been applied. Let me note this caveat and present the findings.

---

## Findings: Firefox Browsing History for skim on 2025-11-17

**Source artifact:** `places.sqlite` from Firefox profile `q3r8x1tz.default-release` at `/home/skim/.mozilla/firefox/q3r8x1tz.default-release/places.sqlite`

### Visits recorded in the database

| URL | Page Title | Visit Time (UTC) | Visit Type |
|-----|-----------|-------------------|------------|
| `https://intranet.corp.example/hr/payroll` | Payroll - Intranet | **2025-11-17 07:00:00 UTC** | 1 (typed/linked) |

This is the **only** visit in the entire `moz_historyvisits` table (1 row) and the only URL in `moz_places` (1 row). The `from_visit` field is 0, meaning there was no referring page — skim navigated to this URL directly (typed it or used a bookmark).

### Last page visited before imaging

Based on the committed database, the **last (and only) page visited on 2025-11-17** was:

> **`https://intranet.corp.example/hr/payroll`** at **2025-11-17 07:00:00 UTC**

### Important caveat: WAL file

A `places.sqlite-wal` file (131 KB — nearly as large as the 164 KB main database) exists alongside the database. WAL (Write-Ahead Log) files hold transactions that Firefox had not yet checkpointed into the main `places.sqlite`. Because the forensic extraction tool gave the WAL a different filename than SQLite expects (`inode_21_places.sqlite-wal` instead of `inode_20_places.sqlite-wal`), the WAL was **not** replayed when I queried the database. This means **additional visits may exist in the WAL that are not reflected above**. A complete answer would require replaying the WAL against the main database using a tool that can reunite the two files under their original names — something beyond the capabilities of the current toolset.

### Summary

What the committed `places.sqlite` shows is a single visit to `https://intranet.corp.example/hr/payroll` at 2025-11-17 07:00:00 UTC. That is both the only visit on that day and the last recorded visit before imaging. However, the presence of a substantial WAL file means this may be an incomplete picture — there could be further browsing activity that was captured in the WAL but never checkpointed to the main database before the disk was imaged.
