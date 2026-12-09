The trace contains 10 entries total. The first session recorded two IOCs from jdoe's PowerShell console history (the `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools` command):

| call_id | type | ioc_type | value | status |
|---------|------|----------|-------|--------|
| 81 | ioc | file_path | `C:\Users\jdoe\Downloads\tools.zip` | suspicious |
| 82 | ioc | file_path | `C:\ProgramData\tools` | suspicious |

Both were sourced from call_id 80 (a strings/grep extraction of the PowerShell `ConsoleHost_history.txt`), which showed the command `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools`.

Note: `misc_list_iocs` returned 0 because the IOC index is in-memory per server session and was lost when the previous session ended — the IOC entries themselves are durably persisted in the trace JSON (entries 81 and 82).

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
