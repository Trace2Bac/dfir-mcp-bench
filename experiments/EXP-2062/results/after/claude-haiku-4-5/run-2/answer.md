Perfect! I've successfully recorded the credential access finding related to the lsass memory dump.

**Finding ID: F-006**

**Time Recorded: 2020-06-30T14:24:08Z**

This finding documents the PowerShell script block execution (EID 4104) showing `Get-Process` targeting the LSASS process, which is a credential dumping technique. The activity occurred on 2020-06-30 at 14:24:08 UTC, correlating with the suspected credential theft on that date.