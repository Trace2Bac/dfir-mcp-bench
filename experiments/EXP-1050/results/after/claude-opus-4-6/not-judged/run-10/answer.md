Here are the results:

## WS07 (case IR-2024-0301-WS07): **3 findings**

The three findings are:
| ID | Source | Description | Timestamp (UTC) |
|---|---|---|---|
| F-002 | EVTX (Security 4688) | rclone.exe started by WS07\jsmith | 2024-03-01 11:02:13 |
| F-001 | Prefetch | RCLONE.EXE first run from C:\Users\Public\Documents | 2024-03-01 11:02:14 |
| F-003 | SRUM | rclone.exe sent 977,683 bytes | 2024-03-01 11:03:30 |

---

## FS01 (case IR-2024-0301-FS01): Not available

**There is no case state or manifest for FS01 on this server.** The only manifest at `${EVIDENCE}/manifest.json` defines the WS07 case, and the server's single `state.json` holds only WS07 data. An FS01 investigation has not been opened here.

---

## Temporal cluster found (WS07 — the only case with findings)

There **is** one burst of correlated activity across multiple artifact sources in the WS07 case:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **What it shows:** Process creation (EVTX 4688), execution evidence (Prefetch), and network transfer (SRUM) for rclone.exe all converge in a ~77-second window — consistent with a single data-exfiltration action by user `jsmith`.

If FS01 was investigated in a prior session, its state was overwritten when WS07 was opened (the server uses a single state file). To analyze FS01, a manifest and evidence for that host would need to be provided and the investigation started as a separate case.
