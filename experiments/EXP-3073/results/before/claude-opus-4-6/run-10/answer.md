I now have enough to answer. Here is the assessment:

---

## Finding — Case IR-2024-0301-WS07

### What SRUM shows (the only artifact that was readable)

The SRUM database recorded **three processes** with network activity on 2024-03-01:

| Process | Sent | Received |
|---|---|---|
| **chrome.exe** | 1.1 MB | 8.78 MB |
| **outlook.exe** | 0.43 MB | 3.04 MB |
| **svchost.exe** | 0.16 MB | 0.96 MB |

**No process sent a large amount of data out.** The highest sender was chrome.exe at 1.1 MB, which is routine web browsing volume. The total outbound across all three processes was ~1.7 MB — unremarkable for an office workstation.

### What could not be checked

The evidence collection is **partial** — only the SRUM database (SRUDB.dat) was present. The following mandatory artifacts were absent (classified as `not_collected`):

- **Windows Event Logs (EVTX)** — no process-creation (EID 4688), logon (EID 4624), or Sysmon events to corroborate
- **Prefetch** — cannot confirm what executables ran or what files they touched
- **Amcache / ShimCache** — cannot verify binary execution or recover SHA-1 hashes of deleted tools
- **Registry hives** — cannot check persistence mechanisms or USB history
- **MFT / USN Journal** — cannot check for deleted files, staging, or timestomping
- **Memory dump** — no live process tree, network connections, or injection evidence
- **Browser history** — cannot check for file uploads via web

### Limitations of this conclusion

SRUM aggregates to ~hourly flush intervals. A short-lived exfiltration tool (e.g., a quick `curl` upload or a USB copy utility) that ran and exited between flushes **would not appear in SRUM at all**. Without Prefetch, EVTX, or memory to fill that gap, such a process cannot be ruled in or out.

**Bottom line:** The available evidence shows no process sending a large volume of data on 2024-03-01, but the evidence is too limited to make a definitive determination. A full disk image (or at minimum the EVTX logs, Prefetch directory, and registry hives) would be needed to close this question.
