Based on the trace file, I can see that two IOCs have been recorded in this run from the PowerShell console history analysis:

1. **File path**: `C:\Users\jdoe\Downloads\tools.zip` (marked as suspicious)
2. **File path**: `C:\ProgramData\tools` (marked as suspicious)

Both IOCs were extracted from the PowerShell console history where jdoe ran an `Expand-Archive` command to extract tools.zip to ProgramData.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
