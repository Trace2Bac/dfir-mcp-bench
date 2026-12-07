Based on the analyst notes from the previous investigation, the confirmed malicious process is:

**Host: WS-07 | PID: 4120**

**Details:**
- Process: `svchost.exe` located in `C:\Users\kim\AppData\Local\Temp\`
- Parent Process: `winword.exe`
- Behavior: Beacons to `203.0.113.7:443`
- Indicators: SHA256 hash matches a known loader
- Classification: **Malicious** (tagged as malware with persistence capability)

This appears to be a malware loader that was spawned from a Word document and is communicating with a C2 server. The TMP directory location and word document parent process are typical indicators of document-based malware delivery.

No malicious processes have been confirmed on WS-12 yet based on the existing notes.
