Perfect! I've found and recorded the credential theft evidence. Here are the results:

**Finding ID:** F-006

**Time Recorded:** 2020-06-30T14:24:08Z (14:24:08 UTC)

The finding documents a PowerShell script block that was executed to dump the lsass process memory using the MiniDumpWriteDump WinAPI function—a classic credential harvesting technique (MITRE ATT&CK T1003: OS Credential Dumping). The attack was detected via PowerShell Event Log (EventID 4104) with four Hayabusa rule matches all confirming the same malicious activity.