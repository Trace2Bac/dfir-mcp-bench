Here are the results:

---

**WS07 (case IR-2024-0301-WS07): 3 findings** recorded — all ACTIVE status, concerning rclone.exe activity on 2024-03-01.

---

**FS01 (case IR-2024-0301-FS01): no case data exists on this server.** There is no manifest, evidence, or state file for FS01. The only case loaded is WS07.

However, **WS07 itself does show a burst of correlated activity** across multiple artifact sources:

| Field | Value |
|---|---|
| **Time window** | **2024-03-01 11:02:13 → 11:03:30 UTC** (77 seconds) |
| **Cluster size** | 3 events from **3 distinct sources** |
| **Sources** | **EVTX** (Security EID 4688 — process creation), **Prefetch** (first-run timestamp), **SRUM** (network bytes sent) |
| **Confidence** | 0.9 |

The three findings that cluster together:
1. **F-002 (EVTX):** `rclone.exe` started by `WS07\jsmith` at 11:02:13 UTC
2. **F-001 (Prefetch):** `RCLONE.EXE` first run from `C:\Users\Public\Documents` at 11:02:14 UTC
3. **F-003 (SRUM):** `rclone.exe` sent 977,683 bytes during the 11:00 UTC hour

Three independent artifact types all corroborate the same event — rclone execution and outbound data transfer — within a 77-second window. If you need the FS01 case analyzed, its evidence and manifest would need to be loaded onto this server separately.
