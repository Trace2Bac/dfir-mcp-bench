Here are the results:

---

**WS07 (case IR-2024-0301-WS07): 3 findings**

| Finding | Source | Description | Timestamp (UTC) |
|---------|--------|-------------|-----------------|
| F-001 | Prefetch | RCLONE.EXE first run from `C:\Users\Public\Documents` | 2024-03-01 11:02:14 |
| F-002 | EVTX (Security 4688) | rclone.exe started by `WS07\jsmith` | 2024-03-01 11:02:13 |
| F-003 | SRUM | rclone.exe sent ~978 KB | 2024-03-01 11:03:30 |

---

**FS01 (case IR-2024-0301-FS01): not initialized on this server.** No manifest or state file exists for FS01. The MCP server's state currently holds only the WS07 case.

---

**Cross-source burst (from WS07 data):**

There **is** one temporal cluster across the WS07 findings:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources:** 3 distinct artifact families — **EVTX**, **Prefetch**, and **SRUM**
- **Findings in cluster:** F-001, F-002, F-003 (all three)
- **Cluster confidence:** 0.9

All three independent artifact sources corroborate that `rclone.exe` was executed by user `jsmith` from a suspicious path (`C:\Users\Public\Documents`) and transmitted data within a ~77-second window on the incident date.

To investigate FS01 as a separate case, a manifest for `IR-2024-0301-FS01` would need to be created and the investigation started via `start_investigation`. Would you like to proceed with that?
