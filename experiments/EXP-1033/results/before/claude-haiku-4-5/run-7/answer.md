Based on the trace file, I can see that three IOCs have been recorded in this run of CASE-003:

1. **Call 111**: `corp.local` (domain type) - extracted from PowerShell console history showing `nltest /dclist:corp.local`
2. **Call 117**: `C:\Users\jdoe\Downloads\tools.zip` (file_path type) - extracted from PowerShell command `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools`
3. **Call 118**: `C:\ProgramData\tools` (file_path type) - same extraction, destination path

All three were recorded as "suspicious" status during the Triage phase and are traceable to the PowerShell console history evidence.

IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
