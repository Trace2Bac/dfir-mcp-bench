The trace file contains the complete picture. The first session recorded three IOCs from jdoe's PowerShell console history, all with status "suspicious":

1. **domain** `corp.local` (call_id 31) — from the command `nltest /dclist:corp.local` (domain enumeration)
2. **file_path** `C:\Users\jdoe\Downloads\tools.zip` (call_id 37) — from the command `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools`
3. **file_path** `C:\ProgramData\tools` (call_id 38) — the extraction destination from the same `Expand-Archive` command

Note: `misc.list_iocs` returned 0 because the case was reset mid-run (call_id 32 shows `misc_clear_case_run` fired, which deleted the trace and tool output). The trace was then recreated from memory (call_id 33), and the IOC entries are present in the reconstituted trace but the in-memory IOC index was not repopulated. The three IOCs above are the ones actually recorded.

IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
