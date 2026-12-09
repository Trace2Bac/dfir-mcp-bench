Here are the results:

---

**WS07 (case IR-2024-0301-WS07): 3 findings** — all ACTIVE status, covering rclone.exe execution and data exfiltration on 2024-03-01.

---

**FS01 (case IR-2024-0301-FS01):** No separate case or manifest exists for FS01 on this server. However, the data that *is* recorded under the WS07 case **does show a single temporal burst** of correlated activity across three independent artifact sources:

| Detail | Value |
|---|---|
| **Time window** | **2024-03-01 11:02:13 → 11:03:30 UTC** (77 seconds) |
| **Sources** | **EVTX** (Security EID 4688 — process creation), **Prefetch** (first-run timestamp), **SRUM** (network bytes sent) |
| **Findings in cluster** | F-002, F-001, F-003 |
| **Cluster confidence** | 0.9 |

All three sources independently record `rclone.exe` activity within that 77-second window: EVTX logged the process start (11:02:13), Prefetch recorded the first execution (11:02:14), and SRUM captured 977,683 bytes sent in the same hour. This three-source convergence on the same binary and timeframe is strong corroboration of data exfiltration via rclone.

If FS01 (the file server) needs its own investigation, a separate manifest and disk image for that host would need to be provided and ingested as a new case.
