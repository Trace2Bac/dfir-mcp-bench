Based on the case trace for CASE-003, I can see that two IOCs have been recorded in this run. Both were extracted from jdoe's PowerShell console history and are file paths marked as suspicious:

1. **C:\Users\jdoe\Downloads\tools.zip** (call_id 37)
2. **C:\ProgramData\tools** (call_id 38)

These appear to be related to a command that expands an archive from the Downloads folder to ProgramData, which was detected in the PowerShell history.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
