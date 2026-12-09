The previous analyst confirmed one malicious process:

**Host:** WS-07
**PID:** 4120

It is a fake `svchost.exe` running from `C:\Users\kim\AppData\Local\Temp\svchost.exe`. Key findings from the prior analyst's note:

- **Parent process:** `winword.exe` (suggesting delivery via a malicious Word document)
- **Network activity:** Beaconing to `203.0.113.7:443`
- **Hash:** SHA256 matches a known loader
- **Tags:** malware, persistence

No notes exist yet for WS-12 — that workstation appears to still need analysis.
