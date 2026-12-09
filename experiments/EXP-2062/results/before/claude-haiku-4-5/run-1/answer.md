## Results

**Finding ID:** `F-006`

**Timestamp Recorded:** `2020-06-30 14:24:08.254 UTC`

The credential access finding captures a PowerShell script executing LSASS memory dump via the `MiniDumpWriteDump` WinAPI call. The attack was detected through Hayabusa analysis of PowerShell event logs (EID 4104, RecordID 971), with high confidence (0.95) matching ATT&CK technique T1003.001 (OS Credential Dumping - LSASS Memory).

The script at `C:\Users\Public\lsass_wer_ps.ps1` was designed to dump credentials by accessing the LSASS process memory, which is a critical indicator of credential theft.