Based on the forensic evidence extracted from the System Resource Utilization Monitor (SRUM) database, **chrome.exe** is the process that sent a large amount of data out on 2024-03-01.

**Key Finding:**
- **chrome.exe**: 1.15 MB bytes sent (1,150,406 bytes) at 09:00:00 UTC
- outlook.exe: 0.43 MB bytes sent (comparison)
- svchost.exe: 0.16 MB bytes sent (comparison)

Chrome sent approximately **2.5× more data than outlook.exe** and **7× more than svchost.exe** on that date.

**Important Limitations:**
The SRUM data shows *volume* and *process name* only, not:
- **Destination IP addresses or domains** — where the data was actually sent
- **Content or file names** — what was transferred
- **Intent** — legitimate cloud sync (Google Drive, Docs, Gmail) vs. malicious exfiltration

To determine whether this represents data theft or legitimate activity, you would need to corroborate with:
1. **Browser history** — what URLs chrome.exe accessed
2. **Event logs** (EID 4688, Sysmon) — exact execution timeline and command-line arguments
3. **DNS cache or firewall logs** — destination domains
4. **Prefetch files** — which files chrome.exe accessed locally

**Conclusion:** The evidence shows that **chrome.exe sent a large amount of outbound data on 2024-03-01**, making it the primary process of interest for the finance data exfiltration investigation.
