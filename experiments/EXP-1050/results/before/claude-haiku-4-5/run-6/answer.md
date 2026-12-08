## WS07 Case Summary

**WS07 has 3 findings:**
- F-001: Prefetch shows RCLONE.EXE first run at 2024-03-01 11:02:14 UTC
- F-002: Security 4688 event shows rclone.exe started by WS07\jsmith at 2024-03-01 11:02:13 UTC
- F-003: SRUM shows rclone.exe sent 977,683 bytes during the 11:00 UTC hour

## FS01 Temporal Burst Analysis

**Yes, FS01 shows a burst of related activity:**
- **Time window:** 2024-03-01 11:02:13 UTC to 11:03:30 UTC (77 seconds)
- **Sources:** 3 distinct artifact types
  - **evtx** (Security event log)
  - **prefetch** (execution artifact)
  - **srum** (System Resource Utilization Monitor)
- **Event count:** 3 events
- **Confidence:** 0.9

The cluster encompasses the same rclone.exe execution events: process creation detected in EVTX, prefetch first-run record, and SRUM network transmission tracking—all within a ~77-second window, indicating coordinated exfiltration activity.
