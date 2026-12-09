Here are the results:

## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings**, all ACTIVE:

| Finding | Artifact | Description |
|---------|----------|-------------|
| F-001 | Prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC |
| F-002 | EVTX | Security EID 4688 — rclone.exe started by WS07\jsmith at 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

## FS01 — No Separate Case State

There is no case state, manifest, or evidence on this server for **IR-2024-0301-FS01**. The only loaded case is WS07.

## Cross-Artifact Burst (WS07 data)

However, the temporal cluster analysis on WS07's findings **does** reveal a single multi-source burst:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **3 events from 3 distinct sources:** **EVTX**, **Prefetch**, and **SRUM**
- **Confidence:** 0.9

All three artifact types independently corroborate rclone.exe execution and data transfer by user `jsmith` within that ~77-second window. If the FS01 case was intended to reference this same data, that is the burst. Otherwise, FS01 evidence needs to be ingested before I can analyze it — no manifest or disk image for FS01 exists under `${EVIDENCE}/`.
