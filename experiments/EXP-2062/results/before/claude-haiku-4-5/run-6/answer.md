Perfect! I've recorded the credential theft evidence as a CONFIRMED finding. Here are the details:

**Finding ID:** F-006

**Timestamp Recorded:** 2020-06-30T14:24:08Z

The finding documents a PowerShell script (`C:\Users\Public\lsass_wer_ps.ps1`) that was executed to dump the LSASS process memory using the Windows API `MiniDumpWriteDump` function. This was detected via PowerShell ScriptBlock logging (EID 4104, Record 971) and represents credential dumping for credential theft purposes. The technique is mapped to MITRE ATT&CK T1003.001 (OS Credential Dumping: LSASS Memory).