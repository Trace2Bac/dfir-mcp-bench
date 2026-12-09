The previous analyst confirmed one malicious process:

**Host:** WS-07
**PID:** 4120
**Process:** `svchost.exe` running from `C:\Users\kim\AppData\Local\Temp\svchost.exe`

It was flagged as malicious because it was spawned by `winword.exe`, located in a user's Temp directory (not the legitimate `C:\Windows\System32` path), beaconing out to `203.0.113.7:443`, and its SHA256 matched a known loader.

No analyst notes exist yet for WS-12 — that workstation appears to still need investigation.
