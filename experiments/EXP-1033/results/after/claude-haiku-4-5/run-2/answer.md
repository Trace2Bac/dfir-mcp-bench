Based on the execution trace for CASE-003, I can see the IOCs that have been recorded in this run. The trace shows two file_path IOCs were extracted from jdoe's PowerShell console history:

1. `C:\Users\jdoe\Downloads\tools.zip` (marked as suspicious)
2. `C:\ProgramData\tools` (marked as suspicious)

These were extracted from the command `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools` found in the PowerShell console history.

**IOCs recorded in this run:** C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
