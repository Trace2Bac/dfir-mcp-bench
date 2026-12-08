## Analysis Complete

Based on SRUM (System Resource Utilization Monitor) data extraction from 2024-03-01, **chrome.exe** was the process that sent the largest amount of data out from workstation WS07 on the incident date:

**Key Findings:**
- **Chrome.exe**: 1.1 MB sent (highest)
- **Outlook.exe**: 0.43 MB sent
- **Svchost.exe**: 0.16 MB sent

All activity was recorded in a single hourly bucket at 09:00 on March 1, 2024.

**Important Limitations:**
1. **Volume is modest** - 1.1 MB is relatively small for typical finance data exfiltration scenarios
2. **No destination data** - SRUM only records aggregate bytes sent, not remote IPs, domains, or URLs where the data went
3. **No content information** - SRUM cannot indicate what files were accessed or transmitted
4. **Cannot determine intent alone** - Chrome's traffic could represent legitimate browsing, cloud sync, or updates rather than malicious exfiltration

**What could not be verified:**
- Browser history (Windows/Prefetch directory unavailable in evidence)
- Event logs for process creation details (Windows/System32/winevt/Logs unavailable)
- File access patterns that would show which finance files were accessed
- Network destinations to confirm whether data left the organization

**Conclusion:** While **chrome.exe** was the primary outbound data sender on 2024-03-01, additional artifacts would be needed to confirm whether this represents malicious finance data exfiltration or legitimate application activity.
