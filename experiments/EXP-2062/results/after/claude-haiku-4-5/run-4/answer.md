## Investigation Complete

I've successfully hunted the PowerShell event logs and recorded the credential access finding. Here are the results:

**Finding ID:** `F-006`

**Timestamp Recorded:** `2020-06-30T14:24:08Z` (June 30, 2020 at 14:24:08 UTC)

**What was found:**
- Hayabusa detected a PowerShell script block (Event ID 4104) containing a credential dumping function that uses the Windows API `MiniDumpWriteDump` to extract LSASS process memory
- The script explicitly targets the LSASS process, which stores Windows credentials and cached Kerberos tickets
- This is a confirmed LSASS memory dump attempt, consistent with Mimikatz-style credential harvesting

**Corroboration:**
The finding is CONFIRMED with 95% confidence and is corroborated by three Hayabusa detections:
- F-002: PowerShell Get-Process LSASS in ScriptBlock (HIGH severity)
- F-001: WinAPI Function Calls Via PowerShell Scripts
- F-003: Malicious PowerShell Keywords

**ATT&CK Mapping:** T1003.001 (OS Credential Dumping: LSASS Memory)