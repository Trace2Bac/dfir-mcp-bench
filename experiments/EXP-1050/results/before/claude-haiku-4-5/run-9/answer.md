## WS07 Findings Count

**WS07 has 3 findings:**
- F-001: Prefetch execution (RCLONE.EXE at 2024-03-01 11:02:14 UTC)
- F-002: Security event log (rclone.exe started by jsmith at 11:02:13 UTC)
- F-003: SRUM network activity (rclone.exe sent ~977 KB in the 11:00 UTC hour)

## FS01 Temporal Cluster

**Yes, FS01 shows a burst of coordinated activity:**

| Metric | Value |
|--------|-------|
| **Time Window** | 2024-03-01 11:02:13 – 11:03:30 UTC (77 seconds) |
| **Event Count** | 3 events |
| **Artifact Sources** | 3: EVTX, Prefetch, SRUM |
| **Confidence** | 0.9 (high) |

The three events correlate across execution (prefetch + event log) and network exfiltration (SRUM) — consistent with the rclone.exe data transfer incident on the incident date.
