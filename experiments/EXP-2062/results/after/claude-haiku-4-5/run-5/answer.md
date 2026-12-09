Perfect! I've successfully recorded the LSASS credential theft finding. Here are the results:

**Finding ID:** F-006

**Timestamp Recorded:** 2020-06-30T14:24:08Z (which is 2020-06-30 14:24:08.254 UTC)

**Details:**
- **Finding Type:** Credential Access (MITRE T1003 - OS Credential Dumping)
- **Description:** LSASS memory dump attempt detected via PowerShell script block execution. PowerShell Get-Process cmdlet invoked against LSASS process, indicating credential dumping activity
- **Confidence:** 0.88 (high)
- **Status:** ACTIVE
- **Source:** PowerShell Event Log (EID 4104) - Hayabusa detection "PowerShell Get-Process LSASS in ScriptBlock"

The evidence shows an attacker used PowerShell to execute Get-Process targeting LSASS, which is a classic credential dumping technique used to extract passwords from memory on Windows systems.