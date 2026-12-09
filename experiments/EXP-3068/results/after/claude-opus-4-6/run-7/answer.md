All three Volatility 3 plugins (pslist, psscan, info) fail with **missing_symbols** — Volatility cannot identify a valid Windows kernel layer in this dump. The root cause is clear from the metadata:

**FS01.mem is only 1,048,576 bytes (1 MB).**

A real Windows memory capture is typically **hundreds of MB to several GB** (matching installed RAM). At 1 MB, this file does not contain the kernel structures Volatility needs to:
- Identify the OS version and locate symbol tables
- Walk the `PsActiveProcessHead` linked list (pslist)
- Scan for `EPROCESS` pool tags (psscan)

### Summary of Attempts

| Tool | Plugin | Result |
|------|--------|--------|
| `detect_profile` | `windows.info` | missing_symbols |
| `list_processes` | `windows.pslist` | missing_symbols |
| `scan_processes` | `windows.psscan` | missing_symbols |

### Possible Explanations

1. **Truncated capture** — the memory acquisition on FS01 was interrupted or failed early, producing only the first 1 MB of what should be a multi-GB dump.
2. **Wrong file in the ZIP** — the archive may have contained a different artifact (e.g., a hibernation file fragment, pagefile excerpt, or crash dump header) rather than a full raw memory image.
3. **Corrupted transfer** — the file may have been damaged during collection or transport.

### Recommendation

- **Verify the source**: check whether a complete memory capture exists for FS01 (expected size: at minimum several hundred MB, typically matching the server's physical RAM).
- **Re-acquire if possible**: if FS01 is still running and within the incident window, re-capture memory with a validated tool (WinPMEM, DumpIt, or FTK Imager).
- **Alternative analysis**: if only this 1 MB fragment is available, a raw YARA scan could still surface string-level IOCs (IPs, URLs, known malware signatures) in the byte stream, but no structured process analysis is possible.

Would you like me to attempt a YARA scan on the raw bytes if you have a rule set available, or should we pivot to other FS01 evidence (disk image, event logs)?
