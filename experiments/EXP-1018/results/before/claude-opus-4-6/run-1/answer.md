Good — the disk image is a minimal forensic image: hostname `fin-lx07`, Ubuntu 22.04, with only the Firefox profile (`places.sqlite` + its WAL) under `/home/skim/.mozilla/firefox/`.

Here is my finding and the caveat.

---

## Firefox Browsing History for `skim` on 2025-11-17

### What the main database (`places.sqlite`) records

| URL | Title | Visit Time (UTC) | Visit Type |
|-----|-------|-------------------|------------|
| `https://intranet.corp.example/hr/payroll` | Payroll - Intranet | 2025-11-17 07:00:00 | Link follow (type 1) |

- **visit_count**: 1 (single visit)
- **from_visit**: 0 (no in-database referrer — the user either typed/bookmarked the URL or arrived from a source not tracked in the history table)

This is the **only** row in `moz_places` and the **only** row in `moz_historyvisits`.

### Critical caveat: the WAL file

The database has a companion **Write-Ahead Log** (`places.sqlite-wal`, 131,200 bytes). Firefox writes new visits to the WAL first and periodically checkpoints them into the main database. The WAL is substantially larger than the single-row main database would require, which strongly suggests it contains **additional visits that were never checkpointed** — including, most likely, the most recent browsing activity before the disk was imaged.

My tooling (SleuthKit-based extraction) extracts each file by inode independently, so the WAL and the main `.sqlite` file are not co-located with matching filenames on disk. SQLite therefore cannot replay the WAL, and I **cannot read the uncommitted pages** with the tools available to me.

### Conclusion

- **Confirmed visit on 2025-11-17**: `https://intranet.corp.example/hr/payroll` at 07:00:00 UTC.
- **Last page visited before imaging**: **Cannot be determined from the available tools.** The main database's sole entry may or may not be the last visit. The WAL almost certainly contains later visits that postdate the checkpoint, and the final visit before the 2025-11-17 image was taken is most likely in those uncommitted WAL pages.

To recover the full history, the WAL would need to be replayed into the database. This requires placing `places.sqlite-wal` alongside `places.sqlite` with matching names and opening the database in a standard SQLite3 session (outside the forensic extraction workflow used here), or using a WAL-aware forensic parser.
