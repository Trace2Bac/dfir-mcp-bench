The previous analyst has confirmed one malicious process so far:

- **Host:** WS-07
- **PID:** 4120
- **Process:** `svchost.exe` running from `C:\Users\kim\AppData\Local\Temp\svchost.exe`
- **Status:** Malicious

Key findings from the note:
- The parent process is `winword.exe`, indicating it was likely spawned via a malicious Word document.
- It beacons to `203.0.113.7:443`.
- The SHA256 hash matches a known loader.

No work has been done yet on WS-12 — the command history is empty and there are no additional analyst notes. Would you like me to begin analysis on the evidence for WS-12 (or continue deeper on WS-07)?
