**2** separate times PowerShell download-and-execute activity was detected on FIN-WS07.

Both instances occurred at **2026-03-14T22:47:05** (March 14, 2026 at 10:47:05 PM UTC).

The detections were based on PowerShell Script Block Logging (Event ID 4104) which captured the characteristic patterns of downloading and executing code—likely involving cmdlets like `IEX` (Invoke-Expression) combined with `DownloadString()` or similar remote code fetching mechanisms.