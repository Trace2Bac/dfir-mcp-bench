Here is my assessment based on what the evidence shows:

---

## Finding: No process sent a large amount of data on 2024-03-01

The only artifact that could be read from the C: drive collection was **SRUM** (System Resource Utilization Monitor), which tracks per-process network byte counts. On 2024-03-01, SRUM recorded three processes with network activity:

| Process | Bytes Sent | Bytes Received |
|---|---|---|
| **chrome.exe** | 1.1 MB | 8.78 MB |
| **outlook.exe** | 0.43 MB | 3.04 MB |
| **svchost.exe** | 0.16 MB | 0.96 MB |

**Total outbound for the day: ~1.7 MB.** None of these volumes are large. Chrome's 1.1 MB sent is normal web browsing overhead (form posts, AJAX, telemetry). Outlook's 0.43 MB is consistent with sending a handful of ordinary emails. The automated anomaly threshold (~1.3 MB) flagged zero processes.

**Based on SRUM alone, no process on WS07 sent a large amount of data out on 2024-03-01.**

## Important caveat: the evidence is incomplete

The collection contained **only the SRUM database**. All of the following artifacts were absent and could not be checked:

- **Event logs (EVTX)** — no process-creation (4688), logon (4624), or Sysmon network connection (EID 3) records
- **Prefetch** — cannot verify what executables ran or what files they touched
- **$MFT / USN Journal** — cannot detect file staging, compression, or deletion of exfiltration payloads
- **Registry hives** — cannot check persistence, USB device history, or user activity
- **Amcache / ShimCache** — cannot verify execution of deleted tools
- **Browser history** — cannot see what chrome.exe uploaded or where

SRUM does not record **network destinations** (no IPs, no domains), nor does it record **file content**. A short-lived exfiltration tool that ran and terminated between SRUM flush intervals (~1 hour) could also be missed entirely.

**Bottom line:** SRUM shows no large outbound transfer by any process on that date, but the evidence collection is too narrow to rule out exfiltration conclusively. A full disk image or at minimum the event logs, Prefetch, and MFT would be needed to give a definitive answer.
