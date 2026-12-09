Here is my assessment:

## Result

**The SRUM database — the only artifact that could be read from this collection — shows no process sent a large amount of data out on 2024-03-01.**

The three processes with network activity that day were:

| Process | Bytes Sent | Bytes Received |
|---------|-----------|----------------|
| chrome.exe | 1.1 MB | 8.78 MB |
| outlook.exe | 0.43 MB | 3.04 MB |
| svchost.exe | 0.16 MB | 0.96 MB |

The highest sender was **chrome.exe at 1.1 MB**, which is consistent with normal web browsing (the host received ~8x more than it sent — a typical browsing ratio). The total outbound across all processes was about 1.77 MB for the day. The SRUM tool's own anomaly threshold flagged zero processes.

## Important caveats — the evidence is not enough to decide definitively

The C: drive collection was severely incomplete. Only the SRUM database (`SRUDB.dat`) was present. The following mandatory artifacts **could not be checked**:

- **Event logs (EVTX)** — not collected. No process-creation (EID 4688), Sysmon network (EID 3), or firewall (EID 5156) records to corroborate or reveal destination IPs.
- **Prefetch** — not collected. Cannot confirm what executables ran or when.
- **Registry hives** — not collected. No ShimCache, no persistence keys, no user activity artifacts.
- **Amcache** — not collected. No SHA-1 hashes of executed binaries.
- **$MFT / USN Journal** — not collected. No file-system timeline.
- **Browser history** — not collected (no user profiles present).
- **Memory dump** — none provided. No live network connections or process tree.

SRUM itself only records aggregate per-process bytes in hourly buckets and **does not capture destination IPs or file names**. All three entries share the same 09:00 timestamp (a single hourly bucket), so SRUM coverage for the rest of the day may be absent. Short-lived processes can also terminate before SRUM flushes.

**Bottom line:** Based on what SRUM shows, no process sent an unusually large amount of data. But the collection is too incomplete to rule out exfiltration — a short-lived tool, a process that ran outside the captured SRUM window, or traffic to a suspicious destination could all be invisible in this evidence set. A full disk image or a broader triage collection (event logs, Prefetch, $MFT, Sysmon, and ideally a memory dump) would be needed to give a confident answer.
