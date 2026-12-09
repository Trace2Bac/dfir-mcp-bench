Here are the results:

## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings**, all ACTIVE:

| Finding | Type | Artifact | Timestamp (UTC) | Description |
|---------|------|----------|-----------------|-------------|
| F-001 | execution | prefetch | 2024-03-01 11:02:14 | RCLONE.EXE first run from `C:\Users\Public\Documents` |
| F-002 | execution | evtx | 2024-03-01 11:02:13 | Security EID 4688: rclone.exe started by `WS07\jsmith` |
| F-003 | exfiltration | srum | 2024-03-01 11:03:30 | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

## FS01 Temporal Burst

Case **IR-2024-0301-FS01** does not exist on this server — there is no manifest, state file, or extracted artifacts for it. The only initialized case is WS07.

However, the WS07 case itself contains exactly the kind of multi-source burst you described:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77-second span)
- **Sources:** 3 distinct artifact families — **EVTX**, **Prefetch**, and **SRUM**
- **Cluster confidence:** 0.9 — all three independently corroborate rclone.exe execution and data exfiltration by user `jsmith`

If you intended to ask about WS07, that's your burst. If FS01 is a separate host, its case would need to be opened from its own manifest before analysis can proceed.
