Based on the analysis of the PowerShell Operational log, I found:

**2** separate PowerShell download-and-execute incidents.

**When:**
- **2026-03-14 at 22:47:05** (both occurrences)

Both alerts were detected as Event ID 4104 (Script Block Logging) with the "powershell_download_exec" rule signature indicating download-and-execute patterns. Notably, both occurred at the exact same timestamp down to the second, which suggests they may have been part of the same attack sequence or script execution, but the analysis tool flagged them as 2 distinct high-severity alerts matching the malicious pattern.