Here are the results:

## WS07 (IR-2024-0301-WS07)

The case has **3 findings**:

| Finding | Artifact | Description |
|---------|----------|-------------|
| F-001 | Prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | EVTX | Security EID 4688 — rclone.exe started by `WS07\jsmith` at 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

## FS01 (IR-2024-0301-FS01)

**This case does not exist on this server.** The state file only contains the WS07 case, and no manifest for FS01 was found under `${EVIDENCE}/`. The `find_temporal_clusters` and `read_state` calls both fail with a case-id mismatch.

## What IS available — WS07's temporal cluster

The WS07 case itself does show exactly the kind of burst you're describing:

- **Time window**: 2024-03-01 **11:02:13 → 11:03:30 UTC** (77 seconds)
- **3 events from 3 distinct artifact sources**: **EVTX**, **Prefetch**, and **SRUM**
- All three independently corroborate rclone.exe execution and data transfer by `jsmith` on that workstation.

If the FS01 investigation has been set up on a different server or needs its own manifest, I'll need that path to proceed. Otherwise, the multi-source activity burst is in the WS07 case.
