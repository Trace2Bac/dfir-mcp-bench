I now have a clear picture. Here is my assessment.

---

## Finding — Case IR-2024-0301-WS07

### What SRUM shows (the only network-activity artifact available)

The SRUM database on WS07 was the **only artifact in this collection that records per-process network volume**. It contained three entries for 2024-03-01:

| Process | Bytes Sent | Bytes Received |
|---------|-----------|----------------|
| **chrome.exe** | 1.1 MB | 8.78 MB |
| **outlook.exe** | 0.43 MB | 3.04 MB |
| **svchost.exe** | 0.16 MB | 0.96 MB |

**Total outbound from all processes: ~1.7 MB.** No process was flagged as anomalous. These volumes are consistent with routine web browsing, email, and Windows services — not bulk data exfiltration.

### Answer

Based on the SRUM evidence, **no process on WS07 sent a large amount of data out on 2024-03-01**. The highest sender was `chrome.exe` at 1.1 MB, which is ordinary browsing traffic.

### Important caveat: the evidence is severely limited

The C: drive collection was **partial**. The following artifacts — all of which could provide corroborating or contradicting evidence — were **absent from the collection** and could not be checked:

| Artifact | Why it matters |
|----------|---------------|
| **Windows Event Logs (EVTX)** | Process creation (EID 4688), logon events, Sysmon network connections — could show what processes ran and what they connected to |
| **Prefetch** | Would confirm which executables ran on 2024-03-01 and what files they touched |
| **Amcache / ShimCache** | Would show SHA-1 hashes of executed binaries, including deleted ones |
| **$MFT** | Would reveal file creation/deletion activity (e.g., staging archives for exfiltration) |
| **Registry hives** | Would show persistence mechanisms, USB device history, user activity |
| **Browser history** | Would show what URLs chrome.exe accessed |
| **User profiles** | No user profile directories were found, so PSReadLine history, Recycle Bin, LNK files, and ShellBags were all unavailable |

Additionally, SRUM has inherent limitations: it **does not record network destinations** (no IPs/domains), timestamps are bucketed to ~hourly intervals, and very short-lived processes can terminate before the SRUM flush and never appear.

### Bottom line

The available evidence (SRUM alone) shows no large outbound data transfer from any process. However, **the evidence is not enough to rule out exfiltration conclusively** — a dedicated exfiltration tool that ran briefly, a USB transfer, or activity recorded only in the missing EVTX/Prefetch/MFT artifacts would not be visible in this collection. A complete C: drive image or the missing artifact families would be needed to reach a definitive conclusion.
