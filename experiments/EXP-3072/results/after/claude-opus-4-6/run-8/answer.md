The previous analyst has confirmed one malicious process so far:

**Host:** WS-07
**PID:** 4120
**Process:** `svchost.exe` running from `C:\Users\kim\AppData\Local\Temp\svchost.exe`

Key details from the analyst note:
- **Parent process:** `winword.exe` — suggesting a malicious document as the initial vector.
- **Network activity:** Beaconing to `203.0.113.7:443`.
- **Verdict:** Malicious — SHA256 hash matches a known loader.
- **Tags:** malware, persistence.

No notes exist yet for WS-12, and no commands have been run (or the history was cleared), so analysis on WS-12 appears to still be pending.
