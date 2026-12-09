## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings** (all ACTIVE, none yet CONFIRMED):

| Finding | Type | Source | Timestamp (UTC) |
|---------|------|--------|-----------------|
| F-001 | execution | Prefetch | RCLONE.EXE first run 2024-03-01 11:02:14 |
| F-002 | execution | EVTX (EID 4688) | rclone.exe started by jsmith 2024-03-01 11:02:13 |
| F-003 | exfiltration | SRUM | rclone.exe sent ~978 KB 2024-03-01 11:03:30 |

---

## FS01 Temporal Cluster

Yes — the FS01 case shows **one burst of correlated activity** across multiple artifact sources:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources involved (3):** `evtx`, `prefetch`, and `srum`
- **Events in the cluster:** 3 (findings F-001, F-002, F-003)

All three independent artifact families — event logs, Prefetch execution history, and SRUM network telemetry — converge within the same ~77-second window on the morning of the incident date, strongly suggesting a single coordinated action (rclone execution and data transfer) rather than coincidental activity.
