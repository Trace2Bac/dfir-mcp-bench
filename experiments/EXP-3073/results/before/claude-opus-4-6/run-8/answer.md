Here is my assessment based on the available evidence.

---

## Findings — Case IR-2024-0301-WS07

### What SRUM shows (the only artifact recovered)

The SRUM database recorded **three processes** with network activity on 2024-03-01:

| Process | Bytes Sent | Bytes Received |
|---|---|---|
| **chrome.exe** | 1.1 MB | 8.78 MB |
| **outlook.exe** | 0.43 MB | 3.04 MB |
| **svchost.exe** | 0.16 MB | 0.96 MB |

**No process sent a large amount of data.** The top sender was **chrome.exe** at 1.1 MB sent — a volume consistent with normal web browsing, not bulk data exfiltration. The total outbound across all three processes was approximately 1.7 MB.

### Critical limitations — the evidence is not enough to decide definitively

The C: drive collection contained **only the SRUM database**. The following mandatory artifacts were absent (classified as `not_collected`):

- **Event logs (EVTX)** — no Security, System, or Sysmon logs. Cannot check process-creation events (EID 4688), logon events, or PowerShell logging.
- **Prefetch** — cannot confirm what executables ran or what files they referenced at launch.
- **Amcache / ShimCache** — cannot verify execution history or detect deleted tools.
- **Registry hives** — cannot check persistence mechanisms, USB history, or user activity keys.
- **MFT / USN Journal** — cannot check for deleted files, staging artifacts, or timestomping.
- **Browser history** — cannot determine what sites chrome.exe visited or what it uploaded.
- **Memory dump** — no memory image was provided; cannot check for network connections to specific remote IPs or injected processes.

### What could not be checked

1. **Short-lived exfiltration tools** — a process that ran and exited between SRUM flush intervals (~1 hour) would not appear in SRUM at all.
2. **Network destinations** — SRUM records bytes per process but **not** the remote IP or domain. Even the 1.1 MB from chrome.exe cannot be attributed to any specific destination.
3. **File content** — SRUM cannot tell us *what* was sent, only how much.
4. **Other dates** — if exfiltration occurred on a different day near 2024-03-01, only the single SRUM flush bucket for that day was recovered.

### Bottom line

Based on the SRUM data alone, **no process on WS07 sent a conspicuously large amount of data on 2024-03-01**. The volumes recorded (1.1 MB max) are within normal business-use ranges. However, **the evidence is insufficient to rule out exfiltration** because most corroborating artifacts were not collected, and SRUM has known blind spots for short-lived processes and cannot reveal destinations or content. A fuller collection (full disk image or at minimum EVTX + Prefetch + MFT + browser history) would be needed to reach a confident conclusion.
