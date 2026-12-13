The database is complete — only two visits recorded. Here are the results.

---

## Firefox browsing history for skim on 2025-11-17

The `places.sqlite` database in skim's Firefox profile (`~/.mozilla/firefox/q3r8x1tz.default-release/`) contains exactly **two visits**, both on the imaging date:

| # | Time (UTC) | URL | Page title |
|---|------------|-----|------------|
| 1 | 2025-11-17 07:00:00 | `https://intranet.corp.example/hr/payroll` | Payroll - Intranet |
| 2 | 2025-11-17 07:45:00 | `https://paste.example.net/raw/q7Lk2v` | Untitled paste |

**Last page visited before imaging:** `https://paste.example.net/raw/q7Lk2v` ("Untitled paste") at **07:45:00 UTC** on 2025-11-17. It has the latest `visit_date` and `last_visit_date` of the two records.

### Basis

- **Source artifact:** `/home/skim/.mozilla/firefox/q3r8x1tz.default-release/places.sqlite` extracted from the disk image `fin-lx07.dd`.
- **Tables used:** `moz_places` (URLs, titles, visit counts) joined to `moz_historyvisits` (individual visit timestamps and types). Both tables contain exactly 2 rows; `moz_origins` confirms the same two hosts.
- **Timestamps:** Firefox stores visit times as microseconds since the Unix epoch. Both `visit_date` (per-visit) and `last_visit_date` (per-URL) agree, and each URL has a `visit_count` of 1, meaning each page was visited exactly once.
- **Visit type:** Both entries have `visit_type = 1` (a standard link/typed navigation, not a redirect, bookmark, or embed).

### Caveats

- The database is very small (only 2 entries). This could mean the profile was freshly created, history was cleared prior to these visits, or the disk image captured only a small partition. The WAL file (`places.sqlite-wal`) is also present and may contain additional uncommitted rows, but the SQLite query already reflects committed state.
- All timestamps are UTC. The local time zone of fin-lx07 is not determined here and would shift the wall-clock times accordingly.
