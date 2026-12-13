Here are my findings:

---

## Firefox browsing history for skim on 2025-11-17

### Confirmed visit (from `places.sqlite`)

| URL | Title | Visit Time (UTC) | Visit Type |
|-----|-------|-------------------|------------|
| `https://intranet.corp.example/hr/payroll` | Payroll - Intranet | **2025-11-17 07:00:00** | Link follow (type 1) |

This is the **only visit recorded in the checkpointed database**, so based on that data alone it is both the first and the last visit of the day.

### Important caveat: unrecovered WAL data

The Firefox profile also contains a **`places.sqlite-wal`** file (131 KB — nearly as large as the 164 KB main database). This Write-Ahead Log holds visit records that Firefox had not yet checkpointed into `places.sqlite` at the time of imaging. It almost certainly contains additional visits.

I could not replay the WAL because:
- WAL files are not standalone databases; SQLite replays them only when a file named exactly `places.sqlite-wal` sits next to `places.sqlite` in the same directory.
- The forensic extraction tool stores each file individually under inode-prefixed names (`inode_20_places.sqlite`, `inode_21_places.sqlite-wal`), breaking the co-location requirement.

### What this means

**A complete answer to "which websites did skim visit that day" and "which page was last" cannot be given with the tools available.** The one confirmed visit is to the corporate payroll page at 07:00 UTC, but the 131 KB WAL file very likely holds additional — possibly many — visits that would include the actual last page before imaging.

### How to resolve

To recover the full history, copy the extracted `places.sqlite` and `places.sqlite-wal` to the same temporary directory under their original names, then open the database with `sqlite3`. SQLite will automatically replay the WAL, making all uncommitted visits queryable.
