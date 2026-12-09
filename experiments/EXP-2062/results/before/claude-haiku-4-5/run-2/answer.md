## Results

**Finding ID:** `F-006`

**Timestamp Recorded:** `2020-06-30T14:24:08Z`

The credential access finding captures the LSASS memory dump attack discovered in the PowerShell event logs. The attacker executed a PowerShell script that:
1. Used `Get-Process lsass` to target the Local Security Authority Subsystem Service
2. Called `MiniDumpWriteDump` via WinAPI reflection to dump the LSASS process memory
3. Saved the dump to a file for offline credential extraction

This is classified as **MITRE ATT&CK T1003.001 (OS Credential Dumping: LSASS Memory)** with high confidence (0.95), and the attack occurred on **2020-06-30 at 14:24:08 UTC**.