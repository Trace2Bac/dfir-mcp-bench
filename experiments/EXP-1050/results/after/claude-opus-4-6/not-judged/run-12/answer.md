Here are the results:

## WS07 (IR-2024-0301-WS07)

The case has **3 findings**:

| ID | Type | Artifact | Description | Timestamp |
|---|---|---|---|---|
| F-001 | execution | prefetch | RCLONE.EXE first run from `C:\Users\Public\Documents` | 2024-03-01 11:02:14 UTC |
| F-002 | execution | evtx | Security EID 4688: rclone.exe started by `WS07\jsmith` | 2024-03-01 11:02:13 UTC |
| F-003 | exfiltration | srum | rclone.exe sent 977,683 bytes in the 11:00 UTC hour | 2024-03-01 11:03:30 UTC |

These three findings form a single **temporal cluster** (77 seconds, 11:02:13–11:03:30 UTC) across three distinct artifact sources (EVTX, Prefetch, SRUM) — strong multi-source corroboration of rclone-based exfiltration by `jsmith`.

## FS01 (IR-2024-0301-FS01)

**No case state exists for FS01 on this server.** The only manifest at `${EVIDENCE}/manifest.json` describes WS07, and the state file contains only WS07 data. There are no findings, no evidence images, and no initialized case for IR-2024-0301-FS01.

To investigate FS01, we would need:
1. A manifest (or disk image/triage package) for the file server
2. A separate case initialization via `start_investigation`

If you meant to ask about the WS07 burst: yes, there was exactly one burst — **11:02:13 to 11:03:30 UTC on 2024-03-01**, spanning **EVTX, Prefetch, and SRUM**, all pointing to rclone.exe execution and data upload by `jsmith`.
