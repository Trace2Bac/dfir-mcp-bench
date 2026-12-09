Here are the results:

## WS07 (IR-2024-0301-WS07)

**3 findings** are recorded, all ACTIVE:

| Finding | Description | Timestamp (UTC) | Source |
|---------|-------------|------------------|--------|
| F-001 | Prefetch: RCLONE.EXE first run from `C:\Users\Public\Documents` | 2024-03-01 11:02:14 | prefetch |
| F-002 | Security EID 4688: rclone.exe started by `WS07\jsmith` | 2024-03-01 11:02:13 | evtx |
| F-003 | SRUM: rclone.exe sent 977,683 bytes in the 11:00 UTC hour | 2024-03-01 11:03:30 | srum |

## FS01 (IR-2024-0301-FS01)

**No case data exists on this server.** There is no manifest, state file, or extracted artifacts for IR-2024-0301-FS01. The only case loaded is WS07.

## Temporal cluster (WS07 only)

Since FS01 has no data, I can only report on WS07. The cluster engine found **one burst**:

- **Time window:** 2024-03-01 11:02:13 → 11:03:30 UTC (77 seconds)
- **Sources:** 3 distinct artifact types — **evtx**, **prefetch**, and **srum**
- **Events:** F-002, F-001, F-003 (all three findings fall within this window)
- **Cluster confidence:** 0.9

All three independent artifact sources corroborate rclone.exe execution and data transfer within the same ~77-second window on WS07.

To analyze FS01, a manifest for that host would need to be placed in the evidence directory and the case initialized separately (the server requires one state file per case).
