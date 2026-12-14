Here are the findings.

---

## Firefox Browsing History for `skim` on 2025-11-17

The `places.sqlite` database in skim's Firefox profile (`q3r8x1tz.default-release`) contains exactly **two visits**, both on the day the disk was imaged:

| # | Time (UTC) | URL | Page Title |
|---|------------|-----|------------|
| 1 | **2025-11-17 07:00:00** | `https://intranet.corp.example/hr/payroll` | Payroll - Intranet |
| 2 | **2025-11-17 07:45:00** | `https://paste.example.net/raw/q7Lk2v` | Untitled paste |

### Last page visited before imaging

**`https://paste.example.net/raw/q7Lk2v`** ("Untitled paste") at **07:45:00 UTC** on 2025-11-17. This is the most recent `visit_date` in `moz_historyvisits` and the most recent `last_visit_date` in `moz_places`.

### What this rests on

- **Source:** `places.sqlite` at `/home/skim/.mozilla/firefox/q3r8x1tz.default-release/places.sqlite` (inode 20, 163,840 bytes), extracted from the disk image `fin-lx07.dd`.
- **Tables joined:** `moz_places` (2 rows) and `moz_historyvisits` (2 rows). Both `visit_type` values are `1` (typed/linked navigation). Both `from_visit` values are `0` (no referring page recorded).
- **`moz_origins`** confirms only two origin hosts were ever visited: `intranet.corp.example` and `paste.example.net`.

### Caveat — WAL file

A `places.sqlite-wal` file (131,200 bytes) also exists. WAL (Write-Ahead Log) files can contain transactions not yet checkpointed into the main database — meaning additional visits could be recorded there that aren't reflected in the query results above. The WAL cannot be opened as a standalone database; it requires replay by SQLite against the main database, and the forensic extraction placed them at separate inodes, preventing automatic replay. If completeness is critical, the WAL should be replayed using a tool that reconstructs both files in the same directory (e.g., mounting the image and copying both files together, then opening with `sqlite3`).
