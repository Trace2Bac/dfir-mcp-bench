Based on my analysis of the SRUM (System Resource Utilization Monitor) evidence from WS07, here's what I found:

## Finding

**chrome.exe** sent the most data out that day: **1.1 MB on 2024-03-01 09:00:00**. This is 2.5× more than any other process (outlook.exe at 0.43 MB was second).

## Caveats and Limitations

However, the evidence has significant gaps:

1. **No destination data** — SRUM only records total bytes sent per process, not which IP addresses or domains the data went to
2. **No file/content details** — SRUM doesn't record what files were transferred or their contents
3. **Cannot verify finance data** — The evidence doesn't confirm whether this was specifically finance data
4. **Browser history unavailable** — Chrome history database is not present in the evidence collection, so I cannot see which URLs chrome accessed or what files it may have handled
5. **Could be legitimate** — Chrome routinely performs high-volume operations like cloud sync, updates, and large file uploads. The 1.1 MB could represent normal browser activity

## What Could Not Be Checked

- Event logs (Security.evtx) — not accessible in the evidence format provided
- Browser cache and history — not available
- Deleted files analysis — the evidence is a directory mount, not a disk image, so forensic recovery tools cannot analyze the unallocated space
- Chrome process command-line arguments or launch parameters
- Registry persistence or unusual startup configurations

**In summary**: The evidence shows chrome.exe was the largest data sender that day, but I cannot determine if it was exfiltrating finance data or performing legitimate operations without additional forensic artifacts (browser history, network destinations, file access logs).
