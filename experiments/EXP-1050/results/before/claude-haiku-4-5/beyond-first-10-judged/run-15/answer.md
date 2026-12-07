## WS07 Case: Finding Count

**WS07 has 3 findings** (IR-2024-0301-WS07):
- **F-001** (Prefetch): rclone.exe first run at 2024-03-01 11:02:14 UTC
- **F-002** (Event Log 4688): rclone.exe started by WS07\jsmith at 2024-03-01 11:02:13 UTC  
- **F-003** (SRUM): rclone.exe sent 977,683 bytes in the 11:00 UTC hour

---

## FS01 Case: Temporal Activity Burst

**Yes**, FS01 shows a significant burst of coordinated activity:

| Aspect | Details |
|--------|---------|
| **Time Window** | 2024-03-01 11:02:13 – 11:03:30 UTC (77 seconds) |
| **Event Count** | 3 events |
| **Artifact Sources** | 3 distinct sources (100% coverage): |
| | • **EVTX** (event log) |
| | • **Prefetch** (execution artifact) |
| | • **SRUM** (network activity) |
| **Confidence** | 0.9 (high) |

This tight 77-second window with coordinated findings across three independent artifact families (event logs, execution history, and network telemetry) is forensically significant—it shows rclone execution corroborated by both disk evidence and evidence of immediate network exfiltration activity.
