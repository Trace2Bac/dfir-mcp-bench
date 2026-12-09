The previous analyst confirmed one malicious process:

**Host:** WS-07
**PID:** 4120

It is a **svchost.exe** running from `C:\Users\kim\AppData\Local\Temp\svchost.exe`. Key details from the analyst note:

- **Parent process:** `winword.exe` — indicating it was likely spawned via a malicious document.
- **Network activity:** Beaconing to `203.0.113.7:443`.
- **Hash:** SHA256 matches a known loader.
- **Tags:** malware, persistence.

No commands appear in the history (possibly from a prior session), and I don't see evidence files currently staged. Could you provide the memory dumps or disk images for WS-07 and WS-12 so I can continue the investigation?
