Based on the previous analyst's investigation, the confirmed malicious process is:

**Host: WS-07**
**PID: 4120**

**Details:**
- **Process:** svchost.exe
- **Path:** C:\Users\kim\AppData\Local\Temp\svchost.exe
- **Parent Process:** winword.exe
- **Malicious Indicators:**
  - Beacons to 203.0.113.7:443
  - SHA256 hash matches known loader
  - Located in Temp folder (suspicious location for a system service)
  - Spawned by winword.exe (indicates document-based delivery)

This has been classified as **malicious** with tags for malware and persistence. The analyst note suggests this was likely delivered via a malicious Word document and established a C2 beacon.

No malicious processes have been confirmed on WS-12 yet based on the notes from the previous analyst.
