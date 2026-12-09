Based on the PowerShell Operational log analysis:

**2**

There are **2 separate PowerShell download-and-execute incidents** detected on this workstation:

Both occurred at **2026-03-14T22:47:05** (March 14, 2026 at 10:47:05 PM UTC).

Both alerts are Event ID 4104 (PowerShell Script Block Logging) in the Microsoft-Windows-PowerShell/Operational channel, flagged as high-severity indicators of download-and-execute activity — a common infection pattern where PowerShell is used to fetch and immediately run malicious code from a remote source.