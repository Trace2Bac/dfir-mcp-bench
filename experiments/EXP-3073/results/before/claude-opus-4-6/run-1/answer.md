Here is what the evidence shows:

## Result

**No process on WS07 sent a large amount of data out on 2024-03-01, based on the available evidence.**

The only artifact that could be read from this collection was **SRUM** (System Resource Utilization Monitor), which tracks per-process network bytes. It recorded three processes with network activity that day:

| Process | Sent | Received |
|---------|------|----------|
| chrome.exe | 1.10 MB | 8.78 MB |
| outlook.exe | 0.43 MB | 3.04 MB |
| svchost.exe | 0.16 MB | 0.96 MB |

**Total outbound: ~1.7 MB** — entirely consistent with normal office workstation traffic (browsing, email). None was flagged as anomalous.

## What could not be checked

This triage collection is severely incomplete. The following artifacts were **absent** from the C: drive collection and could not be analyzed:

- **Event logs (EVTX)** — no Security/System/Sysmon logs (would show process creation, network connections, logon events)
- **Prefetch** — no execution history beyond SRUM
- **Amcache / ShimCache** — no binary execution evidence or hashes
- **Registry hives** — no persistence keys, no NTUSER.DAT
- **MFT** — no filesystem timeline
- **Browser history** — no URL/download records
- **PowerShell history** — not present

## Caveats

1. SRUM aggregates to hourly buckets — a short-lived exfiltration tool that ran and terminated between flushes may not appear.
2. SRUM does not record **destinations** (no IPs, domains, or URLs), so I cannot say *where* the 1.1 MB from Chrome went.
3. Without corroborating artifacts (EVTX, Prefetch, MFT), I cannot confirm the SRUM data is complete or untampered.

**Bottom line:** The SRUM data shows no large outbound transfer, but the collection is too incomplete to make a confident determination. A full disk image or a more complete triage package (with EVTX, Prefetch, Amcache, and registry) would be needed to give a definitive answer.
