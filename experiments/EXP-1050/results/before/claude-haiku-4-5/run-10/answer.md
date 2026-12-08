## WS07 Case Findings

**WS07 has 3 findings:**

1. **F-001** (Prefetch): RCLONE.EXE first run at 2024-03-01 11:02:14 UTC from C:\Users\Public\Documents
2. **F-002** (Event Log 4688): rclone.exe started by WS07\jsmith at 2024-03-01 11:02:13 UTC
3. **F-003** (SRUM): rclone.exe sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01

---

## FS01 Case: Temporal Activity Burst

**Yes, there was a burst of coordinated activity.** The temporal cluster analysis detected one significant cluster:

- **Time window:** 2024-03-01 11:02:13 to 11:03:30 UTC (77 seconds)
- **Sources (3 artifact types):**
  - **EVTX** (Event Logs) — process creation event
  - **Prefetch** — executable execution record
  - **SRUM** (System Resource Utilization Monitor) — network activity
- **Confidence:** 0.9 (high)

This tightly coordinated burst across three independent artifact families at the same 77-second window strongly indicates simultaneous exfiltration activity—consistent with file server compromise during the suspected data theft incident on 2024-03-01.
