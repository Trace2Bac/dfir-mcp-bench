Here are the results:

---

**WS07 (case IR-2024-0301-WS07): 3 findings**

| Finding | Artifact Source | Description | Timestamp (UTC) |
|---------|----------------|-------------|-----------------|
| F-001 | Prefetch | RCLONE.EXE first run from `C:\Users\Public\Documents` | 2024-03-01 11:02:14 |
| F-002 | EVTX (Security 4688) | rclone.exe started by `WS07\jsmith` | 2024-03-01 11:02:13 |
| F-003 | SRUM | rclone.exe sent 977,683 bytes | 2024-03-01 11:03:30 |

---

**FS01 (case IR-2024-0301-FS01): not found on this server.** There is no manifest, evidence directory, or initialized case state for FS01. Only the WS07 case exists here.

---

**Temporal cluster found — but it belongs to WS07, not FS01:**

The cluster analysis found **1 burst** across the WS07 findings:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources:** 3 independent artifact types — **EVTX**, **Prefetch**, and **SRUM**
- **Findings in cluster:** F-002, F-001, F-003 (all three)

All three sources independently corroborate that `rclone.exe` was executed by user `jsmith` from a non-standard path and transmitted ~978 KB of data within that 77-second window.

If you intended the temporal-cluster question for FS01 specifically, that case needs to be set up on this server with its own manifest and evidence before analysis can proceed. Would you like me to work with what's available on WS07, or do you have an FS01 manifest to point me to?
