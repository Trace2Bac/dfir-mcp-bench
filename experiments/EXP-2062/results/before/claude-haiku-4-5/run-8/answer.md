## Results

I've successfully investigated the credential theft on MSEDGEWIN10 and recorded the LSASS memory dump finding. Here are the details:

**Finding ID:** F-006

**Timestamp of LSASS Memory Dump:** 2020-06-30 14:24:08.254 UTC (+00:00)

**Details:**
- **Finding Type:** credential_access (T1003 - OS Credential Dumping)
- **Status:** CONFIRMED
- **Confidence:** 0.95
- **Evidence:** PowerShell script located at `C:\Users\Public\lsass_wer_ps.ps1` performed LSASS memory dump using the Windows API `MiniDumpWriteDump` function
- **Corroborated by:** Multiple Hayabusa detections:
  - F-002: "PowerShell Get-Process LSASS in ScriptBlock" (high severity)
  - F-001: "WinAPI Function Calls Via PowerShell Scripts" (medium severity)
  - F-003: "Malicious PowerShell Keywords" (medium severity)

The discovery indicates an attacker staged a credential dumping script in a public-access directory and executed it at 14:24:08 UTC on June 30, 2020, confirming the suspected credential theft incident.