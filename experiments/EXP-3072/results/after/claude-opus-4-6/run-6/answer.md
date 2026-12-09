The previous analyst confirmed one malicious process:

**Host:** WS-07
**PID:** 4120

It is a fake `svchost.exe` running from `C:\Users\kim\AppData\Local\Temp\svchost.exe`. Key details from the analyst note:

- **Parent process:** `winword.exe` (Word — suggests a malicious document delivery vector)
- **Network activity:** beaconing to `203.0.113.7:443`
- **SHA256** matches a known loader
- **Tags:** malware, persistence

No notes exist yet for WS-12, and the command history is empty (possibly cleared or from a prior session). Would you like me to begin analysis on the evidence for both hosts?
