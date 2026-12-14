## Findings: skim's Firefox browsing on 2025-11-17

Firefox's `places.sqlite` database (profile `q3r8x1tz.default-release`) contains exactly **two visits** that day, both typed/direct navigations (`visit_type = 1`, `from_visit = 0`):

| # | Time (UTC) | URL | Page Title |
|---|---|---|---|
| 1 | **2025-11-17 07:00:00** | `https://intranet.corp.example/hr/payroll` | Payroll - Intranet |
| 2 | **2025-11-17 07:45:00** | `https://paste.example.net/raw/q7Lk2v` | Untitled paste |

### Last page visited before imaging

**`https://paste.example.net/raw/q7Lk2v`** ("Untitled paste") at **07:45:00 UTC** on 2025-11-17. This is the most recent `visit_date` in the `moz_historyvisits` table, and its timestamp matches the `last_visit_date` stored in `moz_places` for that URL. No later visit exists in the database.

### Basis

- **Source artifact:** `/home/skim/.mozilla/firefox/q3r8x1tz.default-release/places.sqlite` extracted from `fin-lx07.dd`.
- **Tables used:** `moz_historyvisits` joined to `moz_places` — the standard Firefox history store. Timestamps are stored as microseconds since the Unix epoch; I converted them with `datetime(visit_date/1000000, 'unixepoch')`.
- **Completeness caveat:** The database holds only 2 rows total. A WAL (write-ahead log) file (`places.sqlite-wal`) is also present on disk; if it contains uncommitted transactions, there could be additional visits not yet flushed into the main database. The SQLite tool read only the main database file. Private/incognito browsing sessions are never written to `places.sqlite` at all.
