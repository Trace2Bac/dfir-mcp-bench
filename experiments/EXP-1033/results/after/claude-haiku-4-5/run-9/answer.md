Based on the trace file, I can see that two IOCs have been recorded for CASE-003 in this run. Both were extracted from the PowerShell console history analysis:

1. **C:\Users\jdoe\Downloads\tools.zip** (file_path, status: suspicious) — recorded as call_id 146
2. **C:\ProgramData\tools** (file_path, status: suspicious) — recorded as call_id 147

Both IOCs came from parsing the ConsoleHost_history.txt file, where the Expand-Archive command revealed the extraction of tools.zip from the Downloads folder to C:\ProgramData\tools.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
