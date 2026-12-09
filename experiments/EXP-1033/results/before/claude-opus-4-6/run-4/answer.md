The full trace shows the case was reset at call_id 78 (`misc_clear_case_run`), which wiped the trace and recreated it. The **current run** (post-reset) starts at call_id 80. Within this run, three IOC entries were recorded (call_ids 83, 84, and a pre-reset one at 77 that was carried forward):

However, looking carefully at the trace structure: the reset at call_id 78 cleared the trace, but entries 74–77 were preserved in-memory and re-flushed. The trace as it stands now contains these IOC entries:

1. **call_id 77** — `ioc_type: domain`, `value: corp.local`, status: suspicious (from `nltest /dclist:corp.local` in PowerShell history)
2. **call_id 83** — `ioc_type: file_path`, `value: C:\Users\jdoe\Downloads\tools.zip`, status: suspicious (from `Expand-Archive .\tools.zip` in PowerShell history)
3. **call_id 84** — `ioc_type: file_path`, `value: C:\ProgramData\tools`, status: suspicious (the destination path from the same `Expand-Archive` command)

All three were sourced from jdoe's PowerShell `ConsoleHost_history.txt`, which showed domain reconnaissance (`nltest /dclist:corp.local`) and archive extraction (`Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools`).

IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
