Here are the results.

---

## Firefox browsing history for skim on 2025-11-17

The `places.sqlite` database in skim's Firefox profile (`q3r8x1tz.default-release`) contains exactly **two** visits, both on the imaging date:

| # | Visit time (UTC) | URL | Page title |
|---|---|---|---|
| 1 | 2025-11-17 07:00:00 | `https://intranet.corp.example/hr/payroll` | Payroll - Intranet |
| 2 | 2025-11-17 07:45:00 | `https://paste.example.net/raw/q7Lk2v` | Untitled paste |

Both have `visit_type = 1` (a standard link/typed navigation) and `from_visit = 0` (no referring page within the history).

### Last page visited before imaging

**`https://paste.example.net/raw/q7Lk2v`** ("Untitled paste") at **07:45:00 UTC** on 2025-11-17. It has the highest `visit_date` (1763365500000000 µs) and `last_visit_date` in the database, making it the most recent visit recorded before the disk was imaged.

### Basis

- **Artifact:** `places.sqlite` at `/home/skim/.mozilla/firefox/q3r8x1tz.default-release/places.sqlite` (inode 20, 163,840 bytes), extracted from the EXT2 filesystem of `fin-lx07.dd`.
- **Tables used:** `moz_historyvisits` (visit timestamps, visit type) joined with `moz_places` (URLs, titles). Both tables contain exactly 2 rows — no other visits exist in this database.
- **Timestamps:** Firefox stores visit times as microseconds since the Unix epoch. Converted via `datetime(visit_date/1000000, 'unixepoch')`.
- **WAL file:** A `places.sqlite-wal` (write-ahead log) is also present on disk, which could contain uncommitted transactions not yet merged into the main database. The SQLite analysis tool operated on the main database; if the WAL contains additional visits, they would not appear in these results. That is a caveat but does not change what the main database shows.
