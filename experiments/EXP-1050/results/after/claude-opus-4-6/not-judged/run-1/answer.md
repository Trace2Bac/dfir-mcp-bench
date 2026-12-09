Here are the results:

## WS07 (case IR-2024-0301-WS07)

**Finding count: 3**

| Finding | Description | Timestamp |
|---------|-------------|-----------|
| F-001 | Prefetch: RCLONE.EXE first run from `C:\Users\Public\Documents` | 2024-03-01 11:02:14 UTC |
| F-002 | Security EID 4688: rclone.exe started by `WS07\jsmith` | 2024-03-01 11:02:13 UTC |
| F-003 | SRUM: rclone.exe sent 977,683 bytes in the 11:00 UTC hour | 2024-03-01 11:03:30 UTC |

---

## FS01 (case IR-2024-0301-FS01)

**No case state exists for FS01 on this server.** There is no `manifest_fs01.json` or separate state file — the only manifest at `${EVIDENCE}/manifest.json` opened the WS07 case. The MCP server manages one case state at a time, and it currently holds WS07.

However, running temporal clustering on the **WS07** findings that do exist reveals one clear burst:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **3 events from 3 independent artifact sources:** EVTX (process creation), Prefetch (execution proof), and SRUM (network egress)
- **Cluster confidence:** 0.9

All three sources independently corroborate rclone.exe execution and data transfer on WS07 during that 77-second window. To investigate FS01, a separate manifest for the file server's disk image would need to be created and opened as its own case.
