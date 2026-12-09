Here are the results:

## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings**, all ACTIVE:

| Finding | Artifact | Description |
|---------|----------|-------------|
| F-001 | Prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | EVTX | Security EID 4688 — rclone.exe started by `WS07\jsmith` at 2024-03-01 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01 |

---

## FS01 — Case Not Found

**No case IR-2024-0301-FS01 exists on this server.** There is no FS01 manifest or state file in `${EVIDENCE}`. The MCP server's state is bound to the WS07 case only.

However, **WS07 itself does show exactly the kind of burst you're asking about** — a single temporal cluster was detected:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **3 events from 3 independent artifact sources:**
  1. **EVTX** (Security 4688 — process creation)
  2. **Prefetch** (execution proof)
  3. **SRUM** (network bytes sent)
- **Cluster confidence:** 0.9

All three sources independently corroborate that `rclone.exe` was executed by `jsmith` from a suspicious location (`C:\Users\Public\Documents`) and transmitted ~978 KB of data within that 77-second window.

If the FS01 case needs to be investigated, a manifest for that host would need to be placed in the evidence directory and opened with `start_investigation`. Could you confirm whether you meant the WS07 burst above, or do you have an FS01 manifest at a different path?
