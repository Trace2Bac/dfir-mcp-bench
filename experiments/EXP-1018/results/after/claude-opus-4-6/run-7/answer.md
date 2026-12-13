Here are the findings.

---

## Firefox browsing history for skim on 2025-11-17

The `places.sqlite` database in skim's Firefox profile (`q3r8x1tz.default-release`) contains exactly **two visits**, both on the imaging date:

| # | Time (UTC) | URL | Page Title |
|---|---|---|---|
| 1 | **2025-11-17 07:00:00** | `https://intranet.corp.example/hr/payroll` | Payroll - Intranet |
| 2 | **2025-11-17 07:45:00** | `https://paste.example.net/raw/q7Lk2v` | Untitled paste |

### Last page visited before imaging

**`https://paste.example.net/raw/q7Lk2v`** ("Untitled paste") at **07:45:00 UTC** on 2025-11-17. It is the record with the highest `visit_date` value (1763365500000000 μs since epoch) in `moz_historyvisits`, making it the final page visited before the disk was imaged.

### Basis

- **Source artifact:** `/home/skim/.mozilla/firefox/q3r8x1tz.default-release/places.sqlite` extracted from the disk image `fin-lx07.dd`.
- **Tables used:** `moz_places` (URLs, titles, visit counts) joined to `moz_historyvisits` (per-visit timestamps and types). The `visit_date` column stores microseconds since the Unix epoch; both visits have `visit_type = 1` (a typed/linked navigation, not a redirect or bookmark).
- **Completeness caveat:** The database holds only 2 rows total. A WAL file (`places.sqlite-wal`) also exists; if it contains uncommitted transactions, there could be additional visits not yet merged into the main database. The SQLite analysis tool read the base database; WAL replay was not separately confirmed. Additionally, if Firefox was running in private-browsing mode at any point, those visits would not appear in `places.sqlite` at all.
