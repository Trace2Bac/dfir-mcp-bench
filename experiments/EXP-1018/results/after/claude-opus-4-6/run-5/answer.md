The WAL file can't be opened standalone — it's a journal that SQLite normally replays when it opens the main database. The query above already returned the committed history. With a 131 KB WAL alongside a 164 KB main database there could in principle be uncommitted rows, but I have no way to force a WAL replay with the available tools, so the analysis rests on what the main `places.sqlite` contains.

---

## Findings — skim's Firefox history on 2025-11-17

The `moz_places` and `moz_historyvisits` tables in skim's Firefox profile (`q3r8x1tz.default-release/places.sqlite`) contain exactly **two visits**, both on 2025-11-17:

| # | Visit time (UTC) | URL | Page title | Visit type |
|---|---|---|---|---|
| 1 | **2025-11-17 07:00:00** | `https://intranet.corp.example/hr/payroll` | Payroll - Intranet | 1 (link/typed) |
| 2 | **2025-11-17 07:45:00** | `https://paste.example.net/raw/q7Lk2v` | Untitled paste | 1 (link/typed) |

### Last page visited before imaging

**`https://paste.example.net/raw/q7Lk2v`** ("Untitled paste") at **07:45:00 UTC on 2025-11-17**. It has the highest `visit_date` and `last_visit_date` value (`1763365500000000` µs since epoch) of any row in the database.

### Basis of the answer

- **Source artifact:** `places.sqlite` from `/home/skim/.mozilla/firefox/q3r8x1tz.default-release/` on the `fin-lx07.dd` disk image (EXT2 filesystem).
- **Tables used:** `moz_places` (URLs, titles, visit counts) joined with `moz_historyvisits` (per-visit timestamps and types). Both tables contained exactly 2 rows.
- **Timestamps:** Firefox stores visit times as microseconds since the Unix epoch. `datetime(visit_date/1000000, 'unixepoch')` converts them to human-readable UTC.

### Caveat

The `places.sqlite-wal` file (131 KB) exists alongside the main database. If Firefox was still running — or was killed without a clean shutdown — when the disk was imaged, the WAL could hold additional visits not yet checkpointed into the main database. The available tooling cannot replay the WAL independently, so any such visits would be invisible to this analysis.
