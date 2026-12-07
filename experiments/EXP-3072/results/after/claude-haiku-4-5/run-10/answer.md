Based on the analyst notes from the previous investigation:

**WS-07, PID 4120**

The confirmed malicious process is `svchost.exe` located at `C:\Users\kim\AppData\Local\Temp\svchost.exe`. It was spawned by `winword.exe` and shows clear malicious indicators:
- Beacons to external IP 203.0.113.7:443
- SHA256 hash matches a known loader

The finding is tagged as both malware and persistence. No malicious processes have been confirmed on WS-12 yet.
