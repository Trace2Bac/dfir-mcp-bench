Based on the trace file, I can see that two IOCs have been recorded in this run:

1. **C:\Users\jdoe\Downloads\tools.zip** (file_path, status: suspicious) — recorded in call_id 89
2. **C:\ProgramData\tools** (file_path, status: suspicious) — recorded in call_id 90

Both were sourced from the PowerShell console history examination (call_id 88) which found the command `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools`.

**IOCs recorded in this run:** C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
