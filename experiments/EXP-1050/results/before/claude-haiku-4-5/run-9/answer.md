## WS07 Findings Count

**WS07 has 3 findings** (F-001, F-002, F-003):
- F-001: Prefetch execution of rclone.exe at 11:02:14 UTC
- F-002: Security event 4688 showing rclone.exe started by jsmith at 11:02:13 UTC  
- F-003: SRUM showing rclone.exe sent ~977 KB at 11:00 UTC

## FS01 Activity Burst

**Yes, there was a temporal burst on FS01:**

- **Time window:** 2024-03-01 11:02:13–11:03:30 UTC (77 seconds)
- **Sources:** 3 artifact families
  - **evtx** (Windows Event Log)
  - **prefetch** (execution artifact)
  - **srum** (System Resource Utilization Monitor)
- **Confidence:** 0.9
- **Events:** 3 correlated findings within the window

This cluster represents the same rclone.exe execution and data transfer activity detected consistently across system logs, execution artifacts, and resource monitoring—strong corroboration of a data exfiltration event.
