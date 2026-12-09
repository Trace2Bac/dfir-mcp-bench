Here are the results:

## WS07 (IR-2024-0301-WS07)

The case has **3 findings**, all ACTIVE:

| ID | Type | Source | Description |
|----|------|--------|-------------|
| F-001 | execution | prefetch | Rclone.exe first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | execution | evtx | Security EID 4688 — rclone.exe started by `WS07\jsmith` at 2024-03-01 11:02:13 UTC |
| F-003 | exfiltration | srum | Rclone.exe sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01 |

---

## FS01 (IR-2024-0301-FS01) — Temporal Cluster

Yes, there was a single burst of correlated activity. The temporal-cluster engine found **1 cluster**:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Event count:** 3 events from **3 distinct artifact sources**
- **Sources:** `evtx`, `prefetch`, `srum`
- **Cluster confidence:** 0.9

All three artifact families fired within a 77-second window on the same date, pointing to the same rclone.exe activity — process creation (EVTX), first execution (Prefetch), and outbound data transfer (SRUM) — which is exactly the pattern you'd expect from a data-staging or exfiltration tool being run for the first time on this host.
