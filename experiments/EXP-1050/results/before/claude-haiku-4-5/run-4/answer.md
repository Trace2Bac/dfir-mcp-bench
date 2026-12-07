## WS07 Case Summary

**WS07 has 3 findings** (all ACTIVE status):
- **F-001**: Prefetch shows RCLONE.EXE first run at 2024-03-01 11:02:14 UTC
- **F-002**: Security event 4688 shows rclone.exe started by WS07\jsmith at 2024-03-01 11:02:13 UTC  
- **F-003**: SRUM shows rclone.exe sent 977,683 bytes in the 11:00 UTC hour

---

## FS01 Case: Temporal Burst Analysis

**Yes, a significant burst of related activity was detected across multiple sources:**

- **Time window**: 2024-03-01 **11:02:13 to 11:03:30 UTC** (77-second duration)
- **Sources**: 3 distinct artifact types — **evtx** (event logs), **prefetch**, and **srum** (network activity)
- **Event confidence**: 0.9 (high)

The burst captured the same rclone exfiltration activity:
- Event log entry showing process start
- Prefetch execution record
- System Resource Utilization Monitor (SRUM) showing ~978 KB data transfer

This tight temporal correlation across three independent artifact families strongly indicates a coordinated exfiltration event on 2024-03-01 around 11:02 UTC.
