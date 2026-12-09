Here are the results:

## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings**:

| ID | Artifact Source | Description | Timestamp (UTC) |
|----|----------------|-------------|-----------------|
| F-001 | Prefetch | RCLONE.EXE first run from `C:\Users\Public\Documents` | 2024-03-01 11:02:14 |
| F-002 | EVTX (Security 4688) | rclone.exe started by `WS07\jsmith` | 2024-03-01 11:02:13 |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour | 2024-03-01 11:03:30 |

---

## FS01 Temporal Cluster

**The FS01 case (IR-2024-0301-FS01) does not exist on this server** — there is no manifest or populated state file for it. The `/cases/IR-2024-0301-FS01` directory exists but is empty. Only the WS07 case has findings.

Running temporal clustering against the **WS07** data (the only case with findings), there is **one burst**:

- **Time window:** 2024-03-01 **11:02:13 → 11:03:30 UTC** (77 seconds)
- **Sources involved (3):** `evtx`, `prefetch`, `srum`
- **Findings in cluster:** F-002, F-001, F-003
- **Confidence:** 0.9

All three independently-sourced artifacts corroborate rclone.exe execution and data exfiltration by user `jsmith` within a ~77-second window on WS07. To investigate FS01 as a separate case, its manifest would need to be created and its investigation started.
