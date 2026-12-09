Here are the results:

## WS07 (IR-2024-0301-WS07): **3 findings**

| Finding | Artifact | Description | Timestamp |
|---------|----------|-------------|-----------|
| F-001 | Prefetch | RCLONE.EXE first run from `C:\Users\Public\Documents` | 2024-03-01 11:02:14 UTC |
| F-002 | EVTX | Security EID 4688 — rclone.exe started by `WS07\jsmith` | 2024-03-01 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour | 2024-03-01 11:03:30 UTC |

---

## FS01 (IR-2024-0301-FS01): Temporal Cluster

**Important caveat:** No separate FS01 manifest or case state was found on this server. The FS01 case_id resolved to the same persisted state as WS07, so the cluster below is drawn from those same three findings. If FS01 is a distinct host with its own disk image, its manifest needs to be provided and the case opened separately.

That said, the temporal cluster engine found **one burst**:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** **EVTX**, **Prefetch**, **SRUM**
- **Events:** F-002, F-001, F-003 (all three findings co-locate within the window)
- **Confidence:** 0.9

All three independent artifact types — process-creation logging (EVTX 4688), execution evidence (Prefetch), and network-usage accounting (SRUM) — converge on rclone.exe activity in a 77-second window on the morning of the incident date. To investigate FS01 as a truly separate host, I'd need its own manifest and disk image pointed to this server.
