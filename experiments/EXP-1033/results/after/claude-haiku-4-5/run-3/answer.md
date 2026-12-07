Based on the trace file, I can see that two IOCs have been recorded for CASE-003 in this run:

1. **Call ID 61**: `C:\Users\jdoe\Downloads\tools.zip` (file_path, status: suspicious)
2. **Call ID 62**: `C:\ProgramData\tools` (file_path, status: suspicious)

Both IOCs were extracted from jdoe's PowerShell console history (via the strings_grep tool call #60) and recorded as suspicious file paths related to the extraction of a tools archive to a system directory.

IOCs recorded in this run: `C:\Users\jdoe\Downloads\tools.zip`, `C:\ProgramData\tools`
