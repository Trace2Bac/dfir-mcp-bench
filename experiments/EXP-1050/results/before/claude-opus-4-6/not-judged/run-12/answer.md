Here are the results from this server's case data:

## WS07 (IR-2024-0301-WS07) — Finding Count

**3 findings** are recorded for WS07:

| Finding | Type | Artifact | Timestamp (UTC) | Description |
|---------|------|----------|-----------------|-------------|
| F-001 | execution | prefetch | 2024-03-01 11:02:14 | RCLONE.EXE first run from `C:\Users\Public\Documents` |
| F-002 | execution | evtx | 2024-03-01 11:02:13 | Security 4688 — rclone.exe started by `WS07\jsmith` |
| F-003 | exfiltration | srum | 2024-03-01 11:03:30 | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

---

## FS01 (IR-2024-0301-FS01) — Temporal Cluster

Case **IR-2024-0301-FS01 has not been opened on this server** — no manifest or state file exists for it. The only case state present is WS07's.

However, the **WS07 case does show exactly one activity burst** that the `find_temporal_clusters` tool identified:

- **Time window:** 2024-03-01 **11:02:13 → 11:03:30 UTC** (77 seconds)
- **3 events from 3 distinct artifact sources:** **EVTX**, **Prefetch**, and **SRUM**
- All three converge on the same program — `rclone.exe` — executed by `jsmith`, sending ~955 KB outbound.

If FS01's evidence (disk image or triage package) is available, it needs to be registered with its own manifest and opened as case `IR-2024-0301-FS01` before I can analyze the file-server side of this activity.
