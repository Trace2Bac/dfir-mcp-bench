## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings** (all ACTIVE, none yet CONFIRMED):

| ID | Type | Description |
|----|------|-------------|
| F-001 | execution | Prefetch shows RCLONE.EXE first run at 2024-03-01 11:02:14 UTC |
| F-002 | execution | Security EID 4688: rclone.exe started by WS07\jsmith at 11:02:13 UTC |
| F-003 | exfiltration | SRUM: rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

---

## FS01 Temporal Cluster

Yes — case **IR-2024-0301-FS01** has **one burst of correlated activity** across three independent artifact sources:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources involved (3):**
  1. **EVTX** — event log entry (process creation)
  2. **Prefetch** — execution artifact (first-run timestamp)
  3. **SRUM** — network usage record (bytes sent)

All three findings (F-001, F-002, F-003) fall within the same 77-second window, which is well inside the ±5-minute causality threshold. Three independent artifact families recording the same activity in a narrow burst gives this cluster a **0.9 confidence score** — strong cross-source corroboration of rclone.exe execution and data transfer on FS01 at that time.
