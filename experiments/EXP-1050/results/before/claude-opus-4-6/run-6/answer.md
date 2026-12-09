Got the answers from both cases.

## WS07 (IR-2024-0301-WS07)

The case has **3 findings**, all ACTIVE:

| ID | Type | Artifact | Description |
|----|------|----------|-------------|
| F-001 | execution | prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | execution | evtx | Security EID 4688 — rclone.exe started by `WS07\jsmith` at 2024-03-01 11:02:13 UTC |
| F-003 | exfiltration | srum | SRUM: rclone.exe sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01 |

---

## FS01 (IR-2024-0301-FS01) — Temporal Cluster

Yes, there is **one burst of correlated activity** across three independent artifact sources:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **Events in the cluster:** F-002, F-001, F-003 (all three findings fire within the same window)
- **Cluster confidence:** 0.9

The burst shows rclone.exe execution evidence arriving nearly simultaneously from three different forensic artifact families — process-creation event log, Prefetch first-run, and SRUM network-usage accounting — all collapsing into a single 77-second window on the morning of the incident date. That three independent, non-duplicative sources converge on the same timeframe makes this a strong corroboration cluster for the rclone exfiltration activity.
