Here is my assessment.

---

## Findings — Case IR-2024-0301-WS07

### What the evidence shows

The only artifact that could be read from this triage collection was **SRUM** (System Resource Utilization Monitor — `SRUDB.dat`). SRUM records per-process aggregate network byte counts.

On **2024-03-01**, three processes sent data outbound:

| Process | Bytes Sent | MB Sent | Bytes Received | MB Received |
|---|---|---|---|---|
| **chrome.exe** | 1,150,406 | 1.1 MB | 9,203,248 | 8.78 MB |
| **outlook.exe** | 454,969 | 0.43 MB | 3,184,783 | 3.04 MB |
| **svchost.exe** | 167,562 | 0.16 MB | 1,005,372 | 0.96 MB |

**No process sent a large amount of data.** The top sender was **chrome.exe at 1.1 MB sent**, which is a normal volume for routine web browsing. Total outbound traffic across all processes was approximately **1.77 MB** — unremarkable for a business workstation over a workday. SRUM's own anomaly threshold flagged zero processes.

### What could not be checked

The evidence collection was **severely limited** — only the SRUM database was present. The following mandatory artifacts were missing and could not be examined:

- **Windows Event Logs (EVTX)** — not collected. Cannot check for process creation (EID 4688), logon events (4624), PowerShell execution (4104), or Sysmon network connections (EID 3) which would show destination IPs.
- **Prefetch** — not collected. Cannot independently confirm what executables ran or when.
- **Registry hives** (SYSTEM, SOFTWARE, NTUSER.DAT) — not collected. Cannot check ShimCache, Amcache, persistence mechanisms, or USB activity.
- **MFT / USN Journal** — not collected. Cannot check for file creation, deletion, or timestomping.
- **Browser history** — not collected. Cannot determine what sites chrome.exe visited or what it uploaded.
- **Memory dump** — not in scope. Cannot check for injected processes, active network connections with remote IPs, or fileless activity.

### Important caveats

1. **SRUM can miss short-lived processes.** A tool that ran, exfiltrated data, and exited before SRUM's hourly flush would leave no SRUM record.
2. **SRUM does not record destinations** — it shows bytes sent per process but not to where. Even the 1.1 MB from chrome.exe cannot be attributed to a specific destination without EVTX/Sysmon/memory/PCAP.
3. **SRUM does not record file content** — it cannot tell us whether the bytes sent by any process contained finance data.

### Bottom line

Based on the available SRUM evidence, **no process sent a large amount of data out on 2024-03-01**. The highest sender was chrome.exe at 1.1 MB, which is routine. However, the evidence is **not sufficient to rule out exfiltration** because most corroborating artifacts were not collected, and SRUM has known blind spots for short-lived processes and provides no destination information.
