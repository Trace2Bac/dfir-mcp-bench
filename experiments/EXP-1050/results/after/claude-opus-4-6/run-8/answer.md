Here's what I found:

**WS07 (IR-2024-0301-WS07): 3 findings** recorded in state:

| Finding | Description |
|---------|-------------|
| F-001 | Prefetch shows **RCLONE.EXE** first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | Security EID 4688: **rclone.exe** started by `WS07\jsmith` at 2024-03-01 11:02:13 UTC |
| F-003 | SRUM: **rclone.exe** sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01 |

---

**FS01 (IR-2024-0301-FS01): Case not available.** I checked every path I could reach on this server — there is no manifest, evidence directory, or persisted case state for FS01. The MCP server's single state file holds only the WS07 case and rejects queries scoped to a different `case_id`.

To answer the FS01 temporal-cluster question, I would need either:
- A separate manifest (e.g. `${EVIDENCE}/manifest_FS01.json`) with FS01's disk image references, or
- The FS01 case to have already been opened and populated with findings on a separate server instance (the MCP server is single-case-per-state).

If the FS01 evidence is on a different server or needs to be staged here, let me know the manifest path and I can open the case and run `find_temporal_clusters` against it.
