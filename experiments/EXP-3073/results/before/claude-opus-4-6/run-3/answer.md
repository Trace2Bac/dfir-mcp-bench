Here is my answer based on what the evidence shows.

---

## Findings — IR-2024-0301-WS07

**The only artifact that could be read was the SRUM database** (System Resource Usage Monitor — `SRUDB.dat`). It records per-process aggregate network bytes over hourly flush windows.

### SRUM results for 2024-03-01

| Process | Bytes Sent | MB Sent | MB Received |
|---|---|---|---|
| **chrome.exe** | 1,150,406 | 1.1 | 8.78 |
| **outlook.exe** | 454,969 | 0.43 | 3.04 |
| **svchost.exe** | 167,562 | 0.16 | 0.96 |

**No process sent a large amount of data out that day.** The biggest sender was `chrome.exe` at **1.1 MB sent**, which is unremarkable for ordinary web browsing. The tool's own statistical flagging threshold (median + 1.5×) flagged **zero** processes. Total outbound across all three processes was approximately **1.7 MB** — well within normal workstation activity and far below what a finance-data exfiltration would typically produce.

### What could not be checked

The triage collection was very narrow — only the SRUM database was present. The following artifacts were **absent and could not be examined**:

- **Event logs (EVTX)** — no Security, System, or Sysmon logs. Cannot check process-creation events (EID 4688), network connections (Sysmon EID 3), or logon activity (EID 4624).
- **Prefetch** — cannot confirm what executables ran or when.
- **Amcache / ShimCache** — cannot cross-reference executed binary hashes or paths.
- **Registry hives** — no SYSTEM, SOFTWARE, or NTUSER.DAT. Cannot check persistence, USB history, or user activity artifacts.
- **MFT / USN Journal** — not available. Cannot check for file creation, deletion, or staging of archives.
- **Memory dump** — none provided. Cannot check live network connections or hidden processes.

### Important caveats

1. **SRUM can miss short-lived processes** that terminate before its hourly flush — a fast-running exfil tool could escape recording.
2. **SRUM does not record destinations** — it cannot tell us *where* data was sent, only how much and by which process.
3. **Without corroborating artifacts**, we cannot rule out that a process ran, exfiltrated data, and was deleted before SRUM captured it, or that data left via a USB device rather than the network.

### Bottom line

Based on the evidence that **could** be read, no process on WS07 sent a large amount of data out on 2024-03-01. However, the evidence collection is too narrow to reach a definitive conclusion — the missing artifacts listed above would be needed to confirm or rule out exfiltration with confidence.
